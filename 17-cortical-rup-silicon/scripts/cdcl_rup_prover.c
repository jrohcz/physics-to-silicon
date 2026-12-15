/*
 * cdcl_rup_prover.c — Zero-Dependency C99 1-UIP CDCL Prover & Backward RUP Slicer
 *
 * Runs on the untrusted synthesis host (Mac mini) with ZERO pip/library dependencies.
 * Given a binary request file (n_insns, spec_id, param0, param1, code[0..n_insns-1]):
 *   1) Builds the exact same safety + functional CNF via rv32i_rup_gate.h
 *   2) Runs 1-UIP CDCL with VSIDS activity heuristic to prove UNSAT (or find a concrete
 *      128-bit counterexample input tuple DATA_BASE[0..3] if the synthesized code is unsafe/buggy!)
 *   3) Slices the learned conflict clauses backwards (cone-of-influence) into a minimal RUP proof
 *   4) Self-verifies the sliced RUP proof through the exact bare-metal rv32i_verify_rup_gate()
 *   5) Writes the binary RUP proof file (int32_t stream) for transmission over raw UDP to Zero-OS M92p
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <time.h>

#include "../payloads/rv32i_rup_gate.h"

#define CDCL_MAX_CLAUSES  1048576
#define CDCL_MAX_POOL    16777216

typedef struct {
    int32_t  nvars;
    int32_t  norig;
    int32_t  nclauses;
    int32_t  pool_sz;
    int32_t *cl_off;
    int32_t *cl_len;
    int32_t *pool;

    int32_t *w_head;
    int32_t *w_next;

    int8_t  *val;
    int8_t  *phase;
    int32_t *level;
    int32_t *reason;
    int32_t *trail;
    int32_t  trail_sz;
    int32_t  qhead;
    int32_t  trail_lim[RUP_MAX_VARS + 2];
    int32_t  cur_level;

    double   act[RUP_MAX_VARS + 1];
    double   var_inc;
    int8_t   seen[RUP_MAX_VARS + 1];

    /* Recorded learned clauses for RUP output */
    int32_t *rup_out;
    int32_t  rup_sz;
    int32_t  rup_cap;
} cdcl_t;

static inline int8_t cdcl_eval(const cdcl_t *s, int32_t lit) {
    return (lit > 0) ? s->val[lit] : (int8_t)(-s->val[-lit]);
}

static inline void cdcl_watch(cdcl_t *s, int32_t lit, int cid, int slot) {
    int wi = lit + s->nvars;
    int node = 2 * cid + slot;
    s->w_next[node] = s->w_head[wi];
    s->w_head[wi] = node;
}

static inline int cdcl_assign(cdcl_t *s, int32_t lit, int32_t rsn) {
    int8_t ev = cdcl_eval(s, lit);
    if (ev == 1)  return 1;
    if (ev == -1) return 0;
    int32_t v = rup_abs(lit);
    s->val[v] = (lit > 0) ? 1 : -1;
    s->phase[v] = s->val[v];
    s->level[v] = s->cur_level;
    s->reason[v] = rsn;
    s->trail[s->trail_sz++] = lit;
    return 1;
}

static inline void cdcl_emit_rup(cdcl_t *s, const int32_t *lits, int len) {
    if (s->rup_sz + len + 1 > s->rup_cap) {
        s->rup_cap = (s->rup_cap + len + 4096) * 2;
        s->rup_out = (int32_t *)realloc(s->rup_out, (size_t)s->rup_cap * sizeof(int32_t));
    }
    for (int i = 0; i < len; i++) s->rup_out[s->rup_sz++] = lits[i];
    s->rup_out[s->rup_sz++] = 0;
}

/* Returns conflicting clause ID, or -1 if no conflict */
static int cdcl_propagate(cdcl_t *s) {
    while (s->qhead < s->trail_sz) {
        int32_t falsified = -s->trail[s->qhead++];
        int wi = falsified + s->nvars;
        int node = s->w_head[wi];
        int prev = -1;
        while (node != -1) {
            int nxt = s->w_next[node];
            int cid = node >> 1;
            int slot = node & 1;
            int32_t *c = &s->pool[s->cl_off[cid]];
            int clen = s->cl_len[cid];
            int32_t other = c[1 - slot];
            if (cdcl_eval(s, other) == 1) {
                prev = node;
                node = nxt;
                continue;
            }
            int found = -1;
            for (int k = 2; k < clen; k++) {
                if (cdcl_eval(s, c[k]) != -1) { found = k; break; }
            }
            if (found != -1) {
                int32_t nl = c[found];
                c[found] = c[slot];
                c[slot] = nl;
                if (prev == -1) s->w_head[wi] = nxt;
                else            s->w_next[prev] = nxt;
                cdcl_watch(s, nl, cid, slot);
                node = nxt;
            } else {
                if (cdcl_eval(s, other) == -1) {
                    return cid; /* conflict! */
                }
                cdcl_assign(s, other, cid);
                prev = node;
                node = nxt;
            }
        }
    }
    return -1;
}

static void cdcl_backtrack(cdcl_t *s, int tgt_level) {
    if (s->cur_level <= tgt_level) return;
    int lim = s->trail_lim[tgt_level + 1];
    for (int i = s->trail_sz - 1; i >= lim; i--) {
        int32_t v = rup_abs(s->trail[i]);
        s->val[v] = 0;
        s->reason[v] = -1;
        s->level[v] = -1;
    }
    s->trail_sz = lim;
    s->qhead = lim;
    s->cur_level = tgt_level;
}

static void cdcl_bump(cdcl_t *s, int32_t v) {
    s->act[v] += s->var_inc;
    if (s->act[v] > 1e100) {
        for (int i = 1; i <= s->nvars; i++) s->act[i] *= 1e-100;
        s->var_inc *= 1e-100;
    }
}

/* Check if literal `lit` in learned clause is redundant via reason-DAG domination (preserves 1-step RUP!) */
static int cdcl_lit_redundant(cdcl_t *s, int32_t lit, uint32_t abstract_levels) {
    int32_t stack[512];
    int32_t marked[512];
    int top = 0, nmark = 0;
    stack[top++] = lit;
    while (top > 0) {
        int32_t cur = stack[--top];
        int cid = s->reason[rup_abs(cur)];
        if (cid < 0) {
            for (int i = 0; i < nmark; i++) s->seen[marked[i]] = 0;
            return 0;
        }
        const int32_t *c = &s->pool[s->cl_off[cid]];
        int clen = s->cl_len[cid];
        for (int j = 0; j < clen; j++) {
            int32_t v = rup_abs(c[j]);
            if (v == rup_abs(cur) || s->level[v] == 0 || s->seen[v]) continue;
            if (s->reason[v] >= 0 && (((1U << (s->level[v] & 31)) & abstract_levels) != 0U) && top < 512 && nmark < 512) {
                s->seen[v] = 1;
                marked[nmark++] = v;
                stack[top++] = c[j];
            } else {
                for (int i = 0; i < nmark; i++) s->seen[marked[i]] = 0;
                return 0;
            }
        }
    }
    return 1;
}

static int luby_seq(int x) {
    int size, seq;
    for (size = 1, seq = 0; size < x + 1; seq++, size = 2 * size + 1) {}
    while (size - 1 != x) {
        size = (size - 1) >> 1;
        seq--;
        x = x % size;
    }
    return 1 << seq;
}

/* 1-UIP conflict analysis: returns backtrack level and writes learnt[0..*out_len-1] (learnt[0] = asserting lit) */
static int cdcl_analyze(cdcl_t *s, int confl_cid, int32_t *learnt, int *out_len) {
    memset(s->seen, 0, (size_t)(s->nvars + 1));
    int path_c = 0;
    int32_t p = 0;
    int lsz = 1; /* reserve learnt[0] for 1-UIP literal */
    int bt_level = 0;
    int idx = s->trail_sz - 1;
    int cid = confl_cid;

    do {
        int32_t *c = &s->pool[s->cl_off[cid]];
        int clen = s->cl_len[cid];
        for (int j = 0; j < clen; j++) {
            int32_t q = c[j];
            int32_t v = rup_abs(q);
            if (v == rup_abs(p)) continue;
            if (!s->seen[v] && s->level[v] > 0) {
                s->seen[v] = 1;
                cdcl_bump(s, v);
                if (s->level[v] >= s->cur_level) {
                    path_c++;
                } else {
                    learnt[lsz++] = q;
                }
            }
        }
        while (!s->seen[rup_abs(s->trail[idx])]) idx--;
        p = s->trail[idx--];
        cid = s->reason[rup_abs(p)];
        s->seen[rup_abs(p)] = 0;
        path_c--;
    } while (path_c > 0);

    learnt[0] = -p;

    /* Recursive conflict-clause minimization */
    uint32_t abs_lvl = 0U;
    for (int i = 1; i < lsz; i++) abs_lvl |= (1U << (s->level[rup_abs(learnt[i])] & 31));
    int keep_sz = 1;
    for (int i = 1; i < lsz; i++) {
        if (s->reason[rup_abs(learnt[i])] < 0 || !cdcl_lit_redundant(s, learnt[i], abs_lvl)) {
            learnt[keep_sz++] = learnt[i];
        }
    }
    lsz = keep_sz;
    *out_len = lsz;

    /* Put highest-level literal at learnt[1] for proper 2-watched invariant after backtrack */
    if (lsz > 1) {
        int max_i = 1;
        for (int i = 2; i < lsz; i++) {
            if (s->level[rup_abs(learnt[i])] > s->level[rup_abs(learnt[max_i])]) max_i = i;
        }
        int32_t tmp = learnt[1]; learnt[1] = learnt[max_i]; learnt[max_i] = tmp;
        bt_level = s->level[rup_abs(learnt[1])];
    }
    s->var_inc *= 1.05;
    return bt_level;
}

/* Returns 0 = UNSAT (RUP proof recorded), 1 = SAT (counterexample found!), 2 = limit */
static int cdcl_solve(cdcl_t *s, const rup_ws_t *ws) {
    s->nvars = ws->num_vars;
    s->norig = ws->num_orig_clauses;
    s->nclauses = 0;
    s->pool_sz = 0;
    s->trail_sz = 0;
    s->qhead = 0;
    s->cur_level = 0;
    s->var_inc = 1.0;
    s->rup_sz = 0;

    for (int i = 0; i <= 2 * s->nvars + 1; i++) s->w_head[i] = -1;
    for (int v = 1; v <= s->nvars; v++) {
        s->val[v] = 0;
        s->phase[v] = -1;
        s->level[v] = -1;
        s->reason[v] = -1;
        s->act[v] = 0.0;
    }

    for (int cid = 0; cid < ws->num_orig_clauses; cid++) {
        int clen = ws->cl_len[cid];
        const int32_t *c = &ws->pool[ws->cl_off[cid]];
        int id = s->nclauses++;
        s->cl_off[id] = s->pool_sz;
        s->cl_len[id] = clen;
        for (int k = 0; k < clen; k++) {
            s->pool[s->pool_sz++] = c[k];
            s->act[rup_abs(c[k])] += 0.25;
        }
        if (clen == 0) {
            cdcl_emit_rup(s, NULL, 0);
            return 0;
        } else if (clen == 1) {
            if (!cdcl_assign(s, c[0], id)) {
                cdcl_emit_rup(s, NULL, 0);
                return 0;
            }
        } else {
            cdcl_watch(s, c[0], id, 0);
            cdcl_watch(s, c[1], id, 1);
        }
    }

    /* Seed VSIDS priority MSB-to-LSB across the 128 primary input variables! */
    for (int b = 0; b < 32; b++) {
        for (int k = 0; k < 4; k++) {
            int32_t v = ws->in_bits[k][b];
            if (v >= 1 && v <= s->nvars) {
                s->act[v] += 50.0 + 4.0 * (double)b;
            }
        }
    }

    if (cdcl_propagate(s) != -1) {
        cdcl_emit_rup(s, NULL, 0);
        return 0;
    }

    int32_t *learnt = (int32_t *)malloc((size_t)(s->nvars + 4) * sizeof(int32_t));
    int conflicts_since_restart = 0;
    int restart_idx = 0;
    int restart_limit = 100 * luby_seq(restart_idx);

    while (1) {
        int confl = cdcl_propagate(s);
        if (confl != -1) {
            conflicts_since_restart++;
            if (s->cur_level == 0) {
                cdcl_emit_rup(s, NULL, 0);
                free(learnt);
                return 0; /* UNSAT! */
            }
            int lsz = 0;
            int bt = cdcl_analyze(s, confl, learnt, &lsz);
            cdcl_emit_rup(s, learnt, lsz);
            cdcl_backtrack(s, bt);

            if (lsz == 1) {
                int id = s->nclauses++;
                s->cl_off[id] = s->pool_sz;
                s->cl_len[id] = 1;
                s->pool[s->pool_sz++] = learnt[0];
                if (!cdcl_assign(s, learnt[0], id)) {
                    cdcl_emit_rup(s, NULL, 0);
                    free(learnt);
                    return 0;
                }
            } else {
                if (s->nclauses >= CDCL_MAX_CLAUSES || s->pool_sz + lsz > CDCL_MAX_POOL) {
                    free(learnt);
                    return 2;
                }
                int id = s->nclauses++;
                s->cl_off[id] = s->pool_sz;
                s->cl_len[id] = lsz;
                for (int k = 0; k < lsz; k++) s->pool[s->pool_sz++] = learnt[k];
                cdcl_watch(s, learnt[0], id, 0);
                cdcl_watch(s, learnt[1], id, 1);
                cdcl_assign(s, learnt[0], id);
            }
            if (conflicts_since_restart >= restart_limit) {
                cdcl_backtrack(s, 0);
                conflicts_since_restart = 0;
                restart_idx++;
                restart_limit = 100 * luby_seq(restart_idx);
            }
        } else {
            /* Pick unassigned variable with highest VSIDS activity */
            int best_v = 0;
            double best_a = -1.0;
            for (int v = 1; v <= s->nvars; v++) {
                if (s->val[v] == 0 && s->act[v] > best_a) {
                    best_a = s->act[v];
                    best_v = v;
                }
            }
            if (best_v == 0) {
                free(learnt);
                return 1; /* SAT -> Counterexample found! */
            }
            s->cur_level++;
            s->trail_lim[s->cur_level] = s->trail_sz;
            int32_t dlit = (s->phase[best_v] > 0) ? best_v : -best_v;
            cdcl_assign(s, dlit, -1);
        }
    }
}

/*
 * Backwards RUP Slicer (cone-of-influence trimming, like 14-state-geometry/trim.cpp):
 * Removes any learned RUP lemma not needed to derive the final empty clause.
 */
static int32_t *slice_rup_proof(const rup_ws_t *orig_ws, const int32_t *raw_rup, int32_t raw_len, int32_t *out_len) {
    /* Parse raw_rup into lemma offsets */
    int n_lemmas = 0;
    for (int32_t i = 0; i < raw_len; i++) if (raw_rup[i] == 0) n_lemmas++;
    if (n_lemmas <= 1) {
        int32_t *cp = (int32_t *)malloc((size_t)raw_len * sizeof(int32_t));
        memcpy(cp, raw_rup, (size_t)raw_len * sizeof(int32_t));
        *out_len = raw_len;
        return cp;
    }

    int tot = orig_ws->num_orig_clauses + n_lemmas;
    int32_t *off = (int32_t *)malloc((size_t)tot * sizeof(int32_t));
    int32_t *len = (int32_t *)malloc((size_t)tot * sizeof(int32_t));
    int32_t *pool = (int32_t *)malloc((size_t)(orig_ws->pool_used + raw_len) * sizeof(int32_t));
    memcpy(pool, orig_ws->pool, (size_t)orig_ws->pool_used * sizeof(int32_t));
    int psz = orig_ws->pool_used;
    for (int i = 0; i < orig_ws->num_orig_clauses; i++) {
        off[i] = orig_ws->cl_off[i];
        len[i] = orig_ws->cl_len[i];
    }

    int cid = orig_ws->num_orig_clauses;
    int start = 0;
    for (int32_t i = 0; i < raw_len; i++) {
        if (raw_rup[i] == 0) {
            int l = i - start;
            off[cid] = psz;
            len[cid] = l;
            for (int k = 0; k < l; k++) pool[psz++] = raw_rup[start + k];
            cid++;
            start = i + 1;
        }
    }

    uint8_t *keep = (uint8_t *)calloc((size_t)tot, 1);
    keep[tot - 1] = 1; /* empty clause */

    int nvars = orig_ws->num_vars;
    int8_t *val = (int8_t *)calloc((size_t)(nvars + 1), 1);
    int32_t *rsn = (int32_t *)malloc((size_t)(nvars + 1) * sizeof(int32_t));
    int32_t *trail = (int32_t *)malloc((size_t)(nvars + 1) * sizeof(int32_t));
    uint8_t *seen = (uint8_t *)calloc((size_t)(nvars + 1), 1);

    int32_t *wh = (int32_t *)malloc((size_t)(2 * nvars + 2) * sizeof(int32_t));
    int32_t *wn = (int32_t *)malloc((size_t)(2 * tot) * sizeof(int32_t));
    for (int i = 0; i <= 2 * nvars + 1; i++) wh[i] = -1;
    int32_t *units = (int32_t *)malloc((size_t)tot * sizeof(int32_t));
    int nunits = 0;

    for (int c = 0; c < tot; c++) {
        if (len[c] == 1) units[nunits++] = c;
        else if (len[c] >= 2) {
            for (int s = 0; s < 2; s++) {
                int wi = pool[off[c] + s] + nvars;
                int node = 2 * c + s;
                wn[node] = wh[wi];
                wh[wi] = node;
            }
        }
    }

    for (int stop = tot - 1; stop >= orig_ws->num_orig_clauses; stop--) {
        if (!keep[stop]) continue;
        int tsz = 0;
        int confl_src = -2;
        int32_t confl_var = 0;

        for (int u = 0; u < nunits; u++) {
            int uc = units[u];
            if (uc >= stop) break;
            int32_t l = pool[off[uc]];
            int8_t ev = (l > 0) ? val[l] : (int8_t)(-val[-l]);
            if (ev == -1) { confl_src = uc; confl_var = rup_abs(l); break; }
            if (ev == 0) {
                int32_t v = rup_abs(l);
                val[v] = (l > 0) ? 1 : -1;
                rsn[v] = uc;
                trail[tsz++] = l;
            }
        }
        if (confl_src == -2) {
            for (int k = 0; k < len[stop]; k++) {
                int32_t l = -pool[off[stop] + k];
                int8_t ev = (l > 0) ? val[l] : (int8_t)(-val[-l]);
                if (ev == -1) { confl_src = -1; confl_var = rup_abs(l); break; }
                if (ev == 0) {
                    int32_t v = rup_abs(l);
                    val[v] = (l > 0) ? 1 : -1;
                    rsn[v] = -1;
                    trail[tsz++] = l;
                }
            }
        }
        for (int q = 0; confl_src == -2 && q < tsz; q++) {
            int32_t fl = -trail[q];
            int wi = fl + nvars;
            int node = wh[wi], prev = -1;
            while (node != -1) {
                int nxt = wn[node];
                int c = node >> 1, slot = node & 1;
                if (c >= stop) { prev = node; node = nxt; continue; }
                int32_t *cl = &pool[off[c]];
                int clen = len[c];
                int32_t other = cl[1 - slot];
                int8_t oev = (other > 0) ? val[other] : (int8_t)(-val[-other]);
                if (oev == 1) { prev = node; node = nxt; continue; }
                int fnd = -1;
                for (int k = 2; k < clen; k++) {
                    int32_t kl = cl[k];
                    int8_t kev = (kl > 0) ? val[kl] : (int8_t)(-val[-kl]);
                    if (kev != -1) { fnd = k; break; }
                }
                if (fnd != -1) {
                    int32_t nl = cl[fnd]; cl[fnd] = cl[slot]; cl[slot] = nl;
                    if (prev == -1) wh[wi] = nxt; else wn[prev] = nxt;
                    int nwi = nl + nvars;
                    wn[node] = wh[nwi]; wh[nwi] = node;
                    node = nxt;
                } else {
                    if (oev == -1) { confl_src = c; confl_var = rup_abs(other); break; }
                    int32_t v = rup_abs(other);
                    val[v] = (other > 0) ? 1 : -1;
                    rsn[v] = c;
                    trail[tsz++] = other;
                    prev = node; node = nxt;
                }
            }
        }

        if (confl_src >= 0) {
            keep[confl_src] = 1;
            for (int k = 0; k < len[confl_src]; k++) seen[rup_abs(pool[off[confl_src] + k])] = 1;
        }
        if (confl_var > 0) seen[confl_var] = 1;
        for (int i = tsz - 1; i >= 0; i--) {
            int32_t v = rup_abs(trail[i]);
            if (seen[v]) {
                int rc = rsn[v];
                if (rc >= 0) {
                    keep[rc] = 1;
                    for (int k = 0; k < len[rc]; k++) seen[rup_abs(pool[off[rc] + k])] = 1;
                }
                seen[v] = 0;
            }
            val[v] = 0;
        }
        for (int v = 1; v <= nvars; v++) seen[v] = 0;
    }

    int32_t *sliced = (int32_t *)malloc((size_t)(raw_len + 4) * sizeof(int32_t));
    int32_t ssz = 0;
    for (int c = orig_ws->num_orig_clauses; c < tot; c++) {
        if (!keep[c]) continue;
        for (int k = 0; k < len[c]; k++) sliced[ssz++] = pool[off[c] + k];
        sliced[ssz++] = 0;
    }

    free(off); free(len); free(pool); free(keep);
    free(val); free(rsn); free(trail); free(seen);
    free(wh); free(wn); free(units);
    *out_len = ssz;
    return sliced;
}

/*
 * CLI protocol:
 *   cdcl_rup_prover <in_req.bin> <out_proof.bin>
 *   cdcl_rup_prover --verify-only <in_req.bin> <in_proof.bin>
 * in_req.bin:  <uint32 n_insns, uint32 spec_id, uint32 param0, uint32 param1, uint32 code[n_insns]>
 * Prints JSON summary line to stdout; exits 0 if UNSAT & bare-metal RUP verified, 10 if SAT (counterexample), >=20 on structural/RUP error.
 */
int main(int argc, char **argv) {
    int verify_only = 0;
    const char *req_path = NULL;
    const char *prf_path = NULL;
    if (argc == 4 && strcmp(argv[1], "--verify-only") == 0) {
        verify_only = 1;
        req_path = argv[2];
        prf_path = argv[3];
    } else if (argc >= 3) {
        req_path = argv[1];
        prf_path = argv[2];
    } else {
        fprintf(stderr, "Usage: %s [--verify-only] <in_req.bin> <proof.bin>\n", argv[0]);
        return 2;
    }
    FILE *fi = fopen(req_path, "rb");
    if (!fi) return 3;
    uint32_t hdr[4];
    if (fread(hdr, 4, 4, fi) != 4) { fclose(fi); return 4; }
    uint32_t n_insns = hdr[0], spec_id = hdr[1], param0 = hdr[2], param1 = hdr[3];
    if (n_insns == 0 || n_insns > RUP_MAX_INSNS) { fclose(fi); return 20 + RUP_ERR_LEN; }
    uint32_t code[RUP_MAX_INSNS];
    if (fread(code, 4, n_insns, fi) != n_insns) { fclose(fi); return 4; }
    fclose(fi);

    if (verify_only) {
        FILE *fp = fopen(prf_path, "rb");
        int32_t *pbuf = NULL;
        uint32_t plen = 0;
        if (fp) {
            fseek(fp, 0, SEEK_END);
            long fsz = ftell(fp);
            fseek(fp, 0, SEEK_SET);
            if (fsz > 0) {
                plen = (uint32_t)(fsz / 4);
                pbuf = (int32_t *)malloc((size_t)plen * sizeof(int32_t));
                if (fread(pbuf, 4, plen, fp) != plen) { fclose(fp); free(pbuf); return 4; }
            }
            fclose(fp);
        }
        rup_ws_t *vws = (rup_ws_t *)calloc(1, sizeof(rup_ws_t));
        struct timespec vt0, vt1;
        clock_gettime(CLOCK_MONOTONIC, &vt0);
        rup_verdict_t vd = rv32i_verify_rup_gate(vws, code, n_insns, spec_id, param0, param1, pbuf, plen);
        clock_gettime(CLOCK_MONOTONIC, &vt1);
        double vms = (vt1.tv_sec - vt0.tv_sec) * 1e3 + (vt1.tv_nsec - vt0.tv_nsec) / 1e6;
        printf("{\"ok\":%s,\"status\":%u,\"vars\":%u,\"clauses\":%u,\"rup_steps\":%u,\"verify_ms\":%.3f}\n",
               vd.status == RUP_OK ? "true" : "false", vd.status, vd.cnf_vars, vd.cnf_clauses, vd.rup_steps, vms);
        free(pbuf);
        free(vws);
        return vd.status == RUP_OK ? 0 : (int)(20 + vd.status);
    }

    rup_ws_t *ws = (rup_ws_t *)calloc(1, sizeof(rup_ws_t));
    struct timespec t0, t1, t2, t3;
    clock_gettime(CLOCK_MONOTONIC, &t0);
    uint32_t bst = rv32i_build_safety_cnf(ws, code, n_insns, spec_id, param0, param1);
    clock_gettime(CLOCK_MONOTONIC, &t1);
    if (bst != RUP_OK) {
        printf("{\"ok\":false,\"stage\":\"structural\",\"status\":%u}\n", bst);
        free(ws);
        return (int)(20 + bst);
    }

    cdcl_t *solver = (cdcl_t *)calloc(1, sizeof(cdcl_t));
    solver->cl_off = (int32_t *)malloc(CDCL_MAX_CLAUSES * sizeof(int32_t));
    solver->cl_len = (int32_t *)malloc(CDCL_MAX_CLAUSES * sizeof(int32_t));
    solver->pool   = (int32_t *)malloc(CDCL_MAX_POOL * sizeof(int32_t));
    solver->w_head = (int32_t *)malloc((size_t)(2 * RUP_MAX_VARS + 4) * sizeof(int32_t));
    solver->w_next = (int32_t *)malloc(2 * CDCL_MAX_CLAUSES * sizeof(int32_t));
    solver->val    = (int8_t *)malloc((RUP_MAX_VARS + 2));
    solver->phase  = (int8_t *)malloc((RUP_MAX_VARS + 2));
    solver->level  = (int32_t *)malloc((RUP_MAX_VARS + 2) * sizeof(int32_t));
    solver->reason = (int32_t *)malloc((RUP_MAX_VARS + 2) * sizeof(int32_t));
    solver->trail  = (int32_t *)malloc((RUP_MAX_VARS + 2) * sizeof(int32_t));

    int res = cdcl_solve(solver, ws);
    clock_gettime(CLOCK_MONOTONIC, &t2);

    if (res == 1) {
        /* Reconstruct concrete 128-bit counterexample input words! */
        uint32_t cex[4] = {0, 0, 0, 0};
        for (int k = 0; k < 4; k++) {
            for (int b = 0; b < 32; b++) {
                int32_t v = ws->in_bits[k][b];
                if (solver->val[v] > 0) cex[k] |= (1U << b);
            }
        }
        printf("{\"ok\":false,\"stage\":\"sat_counterexample\",\"cex\":[\"0x%08x\",\"0x%08x\",\"0x%08x\",\"0x%08x\"]}\n",
               cex[0], cex[1], cex[2], cex[3]);
        free(ws);
        return 10;
    } else if (res != 0) {
        printf("{\"ok\":false,\"stage\":\"resource_limit\"}\n");
        free(ws);
        return 11;
    }

    int32_t sliced_len = 0;
    int32_t *sliced = slice_rup_proof(ws, solver->rup_out, solver->rup_sz, &sliced_len);

    /* Self-check sliced RUP proof through the exact bare-metal verifier! */
    rup_ws_t *vws = (rup_ws_t *)calloc(1, sizeof(rup_ws_t));
    rup_verdict_t vd = rv32i_verify_rup_gate(vws, code, n_insns, spec_id, param0, param1, sliced, (uint32_t)sliced_len);
    clock_gettime(CLOCK_MONOTONIC, &t3);

    if (vd.status != RUP_OK) {
        printf("{\"ok\":false,\"stage\":\"rup_selfcheck_failed\",\"status\":%u,\"steps\":%u}\n", vd.status, vd.rup_steps);
        return 12;
    }

    FILE *fo = fopen(prf_path, "wb");
    if (!fo) return 5;
    fwrite(sliced, sizeof(int32_t), (size_t)sliced_len, fo);
    fclose(fo);

    double blast_ms = (t1.tv_sec - t0.tv_sec) * 1e3 + (t1.tv_nsec - t0.tv_nsec) / 1e6;
    double prove_ms = (t2.tv_sec - t1.tv_sec) * 1e3 + (t2.tv_nsec - t1.tv_nsec) / 1e6;
    double check_ms = (t3.tv_sec - t2.tv_sec) * 1e3 + (t3.tv_nsec - t2.tv_nsec) / 1e6;
    printf("{\"ok\":true,\"insns\":%u,\"vars\":%u,\"clauses\":%u,\"raw_rup_lits\":%d,\"sliced_rup_lits\":%d,\"rup_steps\":%u,\"proof_bytes\":%d,\"blast_ms\":%.3f,\"prove_ms\":%.3f,\"slice_verify_ms\":%.3f}\n",
           n_insns, vd.cnf_vars, vd.cnf_clauses, solver->rup_sz, sliced_len, vd.rup_steps, sliced_len * 4, blast_ms, prove_ms, check_ms);

    free(sliced);
    free(vws);
    free(ws);
    return 0;
}
