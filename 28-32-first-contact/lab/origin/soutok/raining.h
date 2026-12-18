/* E32F. Four finite wave loops, two finite input lines and the inherited
 * coast. Only eight fixed one-way links enter the coast. The same
 * excitable rule drives every site. No injected clock or weather during
 * playback. A separate observer computes closures for the catalogue. */
#define R32_DAYS 1024u
#define R32_RAIL (R32_DAYS/4u)
#define R32_TICKS (16u*R32_DAYS)
#define R32_BASE 83521u
#define R32_COUNT (R32_BASE+65536u)
#define R32_EXAMPLES 18u
typedef struct {
    uint32_t magic,seed,count,ticks,peak,valid,distinct,days;
    uint32_t example[R32_EXAMPLES];
    uint8_t catalog[R32_COUNT][2],padding[6];
    Water initial[2][R32_RAIL];
    uint64_t orbit[R32_EXAMPLES][R32_TICKS];
    Water basin[R32_EXAMPLES][R32_TICKS];
    uint8_t inlet[R32_EXAMPLES][R32_TICKS];
} Rain32;
typedef struct {Water line[2][R32_RAIL];} Rails32;
typedef struct {Water basin;unsigned mark;} Weather32;
static inline uint64_t lane_next32(uint64_t f){
    return ((f&0x7fff7fff7fff7fffull)<<1)|((f>>15)&0x0001000100010001ull);
}
static inline uint64_t lane_prev32(uint64_t f){
    return ((f&0xfffefffefffefffeull)>>1)|((f&0x0001000100010001ull)<<15);
}
static Water ring_start32(unsigned code,unsigned base){
    uint64_t f=0;
    for(unsigned i=4;i;i--){
        unsigned offset=code%base;
        code/=base;
        if(offset<16)f|=1ull<<(16u*(i-1)+((16u-offset)&15u));
    }
    return (Water){f,lane_prev32(f),lane_prev32(lane_prev32(f))};
}
static inline void ring_tick32(Water *r){
    uint64_t f=r->now;
    r->now=(lane_next32(f)|lane_prev32(f))&~(f|r->ebb|r->dry);
    r->dry=r->ebb;
    r->ebb=f;
}
static inline void rail_tick32(Water *s,unsigned blocks){
    uint64_t carry=0;
    for(unsigned j=0;j<blocks;j++){
        uint64_t f=s[j].now;
        uint64_t adj=(f<<1)|(f>>1)|carry;
        if(j+1<blocks)adj|=s[j+1].now<<63;
        carry=f>>63;
        s[j].now=adj&~(f|s[j].ebb|s[j].dry);
        s[j].dry=s[j].ebb;
        s[j].ebb=f;
    }
}
static inline unsigned outlets32(uint64_t f,uint64_t b,uint64_t g){
    return (unsigned)((f&1u)|((f>>15)&2u)|((f>>30)&4u)|((f>>45)&8u)|
          ((b>>8)&16u)|((g>>7)&32u)|((b&1u)<<6)|((g&1u)<<7));
}
static inline uint64_t springs32(unsigned v){
    return ((uint64_t)(v&1u)<<40)|((uint64_t)(v&2u)<<22)|
           ((uint64_t)(v&4u)<<43)|((uint64_t)(v&8u)<<15)|
           ((v&0x50u)?2u:0u)|((v&0xa0u)?32u:0u);
}
static inline Water small_day32(Water basin,Water orbit,uint64_t sea,unsigned bit,unsigned echo){
    Water lo={0},hi={0};
    *(bit?&hi:&lo)=(Water){4096,8192,16384};
    for(unsigned j=0;j<16;j++){
        unsigned links=outlets32(orbit.now,lo.now,hi.now);
        advance(&basin,sea,springs32(links&(echo?255u:63u)));
        ring_tick32(&orbit);
        rail_tick32(&lo,1);rail_tick32(&hi,1);
    }
    return basin;
}
static __attribute__((noinline)) unsigned closure32(uint8_t dst[2],Water orbit,uint64_t sea,unsigned echo){
    Weather32 q[96];
    unsigned count=2,bits=0,broken=0;
    for(unsigned x=0;x<2;x++)q[x]=(Weather32){small_day32((Water){0},orbit,sea,x,echo),x};
    for(unsigned j=0;j<count;j++){
        for(unsigned x=0;x<2;x++){
            Water a=small_day32(q[j].basin,orbit,sea,x,echo);
            unsigned s=3-(2*q[j].mark+x),y=(unsigned)((a.now>>59)&1u);
            if(j<2)bits|=y<<s;
            else if(((bits>>s)&1u)!=y)broken=1;
            unsigned k=0;
            while(k<count && (q[k].mark!=x || !same32(q[k].basin,a)))k++;
            if(k==count){
                if(count>=96)return 0;
                q[count++]=(Weather32){a,x};
            }
        }
    }
    dst[0]=(uint8_t)(broken?16:bits);dst[1]=(uint8_t)count;
    return count;
}
/* The contiguous scene is evolved separately. There is deliberately no
 * code number, rain schedule, weather label, answer or table in this step. */
static __attribute__((noinline)) unsigned scene32(Water *basin,Water *orbit,Rails32 *r,uint64_t sea){
    unsigned links=outlets32(orbit->now,r->line[0][0].now,r->line[1][0].now);
    advance(basin,sea,springs32(links));
    ring_tick32(orbit);
    rail_tick32(r->line[0],R32_RAIL);
    rail_tick32(r->line[1],R32_RAIL);
    return links;
}
static int rain32(Rain32 *book,Rails32 *r,uint64_t sea,uint32_t seed,int (*guard)(void)){
    if(!seed || !sea || guard())return 1;
    book->seed=seed;book->count=R32_COUNT;book->ticks=R32_TICKS;
    book->peak=book->valid=book->distinct=0;book->days=R32_DAYS;
    memset(book->padding,0,sizeof(book->padding));
    for(unsigned j=0;j<16;j++)book->example[j]=65536u;
    for(unsigned i=0;i<R32_COUNT;i++){
        if(!(i&63u)&&guard())return 2;
        unsigned full=i<R32_BASE;
        unsigned n=closure32(book->catalog[i],ring_start32(full?i:i-R32_BASE,full?17:16),sea,full);
        if(!n)return 3;
        if(n>book->peak)book->peak=n;
        if(full && book->catalog[i][0]<16){
            unsigned code=0,has=1,x=i;
            for(unsigned k=0;k<4;k++){
                if(x%17u==16)has=0;
                code|=(x%17u)<<(4*k);
                x/=17;
            }
            if(has){
                book->valid++;
                unsigned f=book->catalog[i][0];
                if(book->example[f]==65536u){book->example[f]=code;book->distinct++;}
            }
        }
    }
    if(book->distinct!=16u)return 4;
    book->example[16]=0x60bdu;book->example[17]=0x50bdu;
    memset(book->initial,0,sizeof(book->initial));
    for(unsigned j=0;j<R32_DAYS;j++){
        uint64_t pulse=1ull<<(12u+16u*(j%4u));
        Water *line=&book->initial[draw(&seed)&1][j/4];
        line->now|=pulse;line->ebb|=pulse<<1;line->dry|=pulse<<2;
    }
    for(unsigned i=0;i<R32_EXAMPLES;i++){
        Water basin={0},orbit=ring_start32(book->example[i],16);
        memcpy(r->line,book->initial,sizeof(r->line));
        for(unsigned t=0;t<R32_TICKS;t++){
            if(!(t&63u)&&guard())return 5;
            book->orbit[i][t]=orbit.now;
            book->inlet[i][t]=(uint8_t)scene32(&basin,&orbit,r,sea);
            book->basin[i][t]=basin;
        }
        for(unsigned j=0;j<2;j++)for(unsigned k=0;k<R32_RAIL;k++){
            Water w=r->line[j][k];
            if(w.now|w.ebb|w.dry)return 6;
        }
        if(!same32(orbit,ring_start32(book->example[i],16)))return 7;
    }
    if(guard())return 8;
    book->magic=0x32304652u;
    return 0;
}
