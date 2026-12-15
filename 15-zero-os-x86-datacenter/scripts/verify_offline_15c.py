#!/usr/bin/env python3
"""
Offline host verifier for Experiment 15C (requires no M92p hardware and no third-party packages).
- Verifies IEEE CRC32 and header geometry of model/m92p_bitnet_v1.bin
- Extracts the freestanding math (fast_expf, my_sincos_d, my_ln_d, my_exp_d, crc32_ieee)
  and atg-radix 5-trit/byte Transformer engine directly from payloads/zero_os_llm.c
- Compiles a portable host C runner and checks all 593/593 tokens in model/golden_eval.json
"""
import json
import os
import pathlib
import struct
import subprocess
import tempfile
import zlib


def main():
    root = pathlib.Path(__file__).resolve().parent.parent
    model_path = root / "model" / "m92p_bitnet_v1.bin"
    golden_path = root / "model" / "golden_eval.json"
    src_path = root / "payloads" / "zero_os_llm.c"

    blob = model_path.read_bytes()
    hdr = struct.unpack("<16I", blob[:64])
    assert hdr[0] == 0x314E424D and hdr[1] == 1, "Bad MBN1 magic/version"
    payload_len = hdr[11]
    expected_crc = hdr[12]
    assert 64 + payload_len == len(blob), "Length mismatch"
    actual_crc = zlib.crc32(blob[64:]) & 0xFFFFFFFF
    assert actual_crc == expected_crc == 0x2A9820A4, f"CRC mismatch: {actual_crc:#x}"
    print(f"[OK] m92p_bitnet_v1.bin ({len(blob):,} B) header & payload CRC32 = {actual_crc:#010x}")

    src = src_path.read_text()
    s1 = src.index("static uint32_t crc32_ieee")
    s_uart = src.index("/* ============================================================================\n * UART Output")
    s_struct = src.index("typedef struct {\n    const float *attn_norm;")
    s2 = src.index("static void rmsnorm_w")
    s3 = src.index("static uint32_t commit_loaded_model")
    s4 = src.index("/* ============================================================================\n * Raw Ethernet")

    body = src[s3:s4]
    old_gqa = body[body.index("__m256 dotv"):body.index("float wsum = 0.0f;")]
    body = body.replace(
        old_gqa,
        """float sc = 0.0f;
                for (int i = 0; i < LLM_HD; i++) sc += qh[i] * kh[i];
                sc *= scale;
                scores[t] = sc;
                if (sc > maxs) maxs = sc;
            }
            """,
    )
    old_v = body[body.index("__m256 vw ="):body.index("rmsnorm_w(g_h, g_att")]
    body = body.replace(
        old_v,
        """float w = scores[t] * invw;
                const float *vh = g_v_cache + ((size_t)l * LLM_MAX_SEQ + t) * LLM_KVDIM + hkv * LLM_HD;
                for (int i = 0; i < LLM_HD; i++) oh[i] += w * vh[i];
            }
        }
        """,
    )

    c_code = (
        """
#include <stdint.h>
#include <stddef.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
static inline float hw_sqrtf(float x) { return sqrtf(x); }
static void puts_raw(const char *s) { (void)s; }
static void put_dec(uint64_t v) { (void)v; }
static void put_hex(uint64_t v, int n) { (void)v; (void)n; }
#define MBN_MAGIC 0x314E424DU
#define LLM_VOCAB 2048
#define LLM_D 384
#define LLM_NL 6
#define LLM_NH 6
#define LLM_NKV 2
#define LLM_HD 64
#define LLM_KVDIM 128
#define LLM_DFF 1024
#define LLM_MAX_SEQ 256
#define LLM_MAX_RAW (4U * 1024U * 1024U)
"""
        + src[s1:s_uart]
        + src[s_struct:s2]
        + """
static void rmsnorm_w(float *out, const float *x, const float *w, int d) {
    float ss = 0.0f;
    for (int i = 0; i < d; i++) ss += x[i] * x[i];
    float inv = 1.0f / hw_sqrtf(ss / (float)d + g_rms_eps);
    for (int i = 0; i < d; i++) out[i] = (x[i] * inv) * w[i];
}
static void apply_rope_vec(float *vec, int n_heads, uint32_t pos) {
    const float *c = g_rope_cos + (size_t)pos * (LLM_HD / 2);
    const float *s = g_rope_sin + (size_t)pos * (LLM_HD / 2);
    for (int h = 0; h < n_heads; h++) {
        float *v1 = vec + h * LLM_HD, *v2 = v1 + (LLM_HD / 2);
        for (int i = 0; i < LLM_HD / 2; i++) {
            float a = v1[i], b = v2[i];
            v1[i] = a * c[i] - b * s[i];
            v2[i] = a * s[i] + b * c[i];
        }
    }
}
static inline float dot_i8_f32_384(const int8_t *w, const float *x) {
    float s = 0.0f;
    for (int i = 0; i < LLM_D; i++) s += (float)w[i] * x[i];
    return s;
}
"""
        + body
        + """
int main(int argc, char **argv) {
    if (argc < 2) return 2;
    g_raw_buf = calloc(1, LLM_MAX_RAW);
    g_rope_cos = calloc(LLM_MAX_SEQ * 32, 4);
    g_rope_sin = calloc(LLM_MAX_SEQ * 32, 4);
    g_k_cache = calloc(LLM_NL * LLM_MAX_SEQ * LLM_KVDIM, 4);
    g_v_cache = calloc(LLM_NL * LLM_MAX_SEQ * LLM_KVDIM, 4);
    g_x = calloc(LLM_D, 4); g_h = calloc(LLM_D, 4); g_q = calloc(LLM_D, 4);
    g_att = calloc(LLM_D, 4); g_o = calloc(LLM_D, 4); g_ff = calloc(LLM_DFF, 4);
    for (int l = 0; l < LLM_NL; l++) {
        g_layers[l].wq = calloc(20 * LLM_D * 4, 1);
        g_layers[l].wk = calloc(20 * LLM_KVDIM * 4, 1);
        g_layers[l].wv = calloc(20 * LLM_KVDIM * 4, 1);
        g_layers[l].wo = calloc(20 * LLM_D * 4, 1);
        g_layers[l].wup = calloc(20 * LLM_DFF * 4, 1);
        g_layers[l].wdn = calloc(52 * LLM_D * 4, 1);
    }
    FILE *fp = fopen(argv[1], "rb");
    if (!fp) return 3;
    size_t n = fread(g_raw_buf, 1, LLM_MAX_RAW, fp);
    fclose(fp);
    if (commit_loaded_model((uint32_t)n) != 0) return 4;
    int n_stories = 0;
    if (scanf("%d", &n_stories) != 1) return 5;
    int total_tok = 0, match_tok = 0;
    for (int s = 0; s < n_stories; s++) {
        g_pos = 0;
        int np = 0, ng = 0;
        if (scanf("%d %d", &np, &ng) != 2) return 6;
        int pids[256], gids[256];
        for (int i = 0; i < np; i++) scanf("%d", &pids[i]);
        for (int i = 0; i < ng; i++) scanf("%d", &gids[i]);
        for (int i = 0; i < np - 1; i++) llm_forward_step((uint32_t)pids[i], 0);
        uint32_t tok = (uint32_t)pids[np - 1];
        int sm = 0;
        for (int k = 0; k < ng; k++) {
            uint32_t nxt = llm_forward_step(tok, 1);
            total_tok++;
            if ((int)nxt == gids[k]) { match_tok++; sm++; }
            tok = nxt;
        }
        printf("  Golden #%d: %d/%d exact tokens\\n", s + 1, sm, ng);
    }
    printf("[OK] Total verified: %d/%d exact tokens\\n", match_tok, total_tok);
    return (match_tok == total_tok && total_tok > 0) ? 0 : 1;
}
"""
    )

    golden = json.loads(golden_path.read_text())
    inp = [str(len(golden))]
    for g in golden:
        inp.append(f"{len(g['prompt_ids'])} {len(g['gen_ids'])}")
        inp.append(" ".join(map(str, g["prompt_ids"])))
        inp.append(" ".join(map(str, g["gen_ids"])))

    with tempfile.TemporaryDirectory() as tmp:
        c_file = pathlib.Path(tmp) / "verify_15c.c"
        exe_file = pathlib.Path(tmp) / "verify_15c"
        c_file.write_text(c_code)
        cc = os.environ.get("CC", "cc")
        subprocess.run([cc, "-O3", str(c_file), "-lm", "-o", str(exe_file)], check=True)
        out = subprocess.check_output([str(exe_file), str(model_path)], input="\n".join(inp).encode()).decode()
        print(out, end="")


if __name__ == "__main__":
    main()
