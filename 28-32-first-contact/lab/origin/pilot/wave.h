/* A board is 8 by 8 wet or blocked sites. A front lasts one tick.
 * A site that has just been wet must drain before the next wave. */
typedef struct { uint64_t now, ebb, dry; } Water;
static inline uint64_t spread(uint64_t f) {
    return (f>>8) | (f<<8) | ((f & 0x7f7f7f7f7f7f7f7full)<<1)
                            | ((f & 0xfefefefefefefefeull)>>1);
}
static inline void advance(Water *a, uint64_t sea, uint64_t swell) {
    uint64_t bright=(swell | spread(a->now)) & sea & ~(a->now | a->ebb | a->dry);
    a->dry=a->ebb;
    a->ebb=a->now;
    a->now=bright;
}
static inline uint32_t draw(uint32_t *s) {
    uint32_t x=*s;
    x^=x<<13; x^=x>>17; x^=x<<5;
    return *s=x;
}
static inline uint64_t draw64(uint32_t *s) {
    uint64_t h=draw(s);
    return (h<<32)|draw(s);
}
/* Background climate work. Each round is a small independent physical
 * simulation on four shores. Save the activity, not just a delay loop. */
static inline uint64_t survey(uint32_t *s) {
    uint64_t a=draw64(s), b=draw64(s), c=draw64(s), d=draw64(s);
    Water p={0},q={0},r={0},t={0};
    for (unsigned j=0; j<32; j++) {
        uint64_t pulse=1ull<<((a>>(j+1))&7u);
        advance(&p, a|b,pulse);
        advance(&q, b|c,pulse<<24);
        advance(&r, c|d,pulse<<40);
        advance(&t, d|a,pulse<<56);
    }
    return p.now+q.now+r.now+t.now;
}
