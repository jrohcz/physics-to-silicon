/* E32G. Every rain sequence is compiled into spatial positions before
 * the first water step. Execution reuses the unmodified scene32 from F. */
#define R32_G 6u
typedef struct {
    uint32_t magic,seed,days,ticks;
    Water initial[R32_G][2][R32_RAIL];
    uint64_t orbit[R32_G][R32_TICKS];
    Water basin[R32_G][R32_TICKS];
    uint8_t inlet[R32_G][R32_TICKS];
} RainExtra;
static inline void pour32(Water in[2][R32_RAIL],unsigned j,unsigned bit){
    uint64_t front=1ull<<(12u+16u*(j%4u));
    Water *w=&in[bit][j/4];
    w->now|=front;w->ebb|=front<<1;w->dry|=front<<2;
}
static void initial_rain32g(Water in[2][R32_RAIL],unsigned i,uint32_t seed){
    if(i<2){
        pour32(in,0,i);
        for(unsigned j=1;j<R32_DAYS;j++)pour32(in,j,1u-(j&1u));
    }else{
        const unsigned intro[8]={3,0,1,0,2,1,2,3};
        const unsigned spell[4]={7,11,19,25};
        for(unsigned j=0;j<4;j++)pour32(in,j,j==1u?i&1u:1u);
        for(unsigned u=0;u<204;u++){
            unsigned s=i>=4?((draw(&seed)>>8)&1u):(u<8?intro[u]:(draw(&seed)&3u));
            unsigned code=spell[s];
            for(unsigned k=0;k<5;k++)pour32(in,4+u*5+k,(code>>(4-k))&1u);
        }
    }
}
static int rain_extra(RainExtra *extra,Rails32 *r,uint64_t sea,uint32_t seed,int (*guard)(void)){
    if(!seed || !sea || guard())return 1;
    extra->seed=seed;extra->days=R32_DAYS;extra->ticks=R32_TICKS;
    memset(extra->initial,0,sizeof(extra->initial));
    for(unsigned i=0;i<R32_G;i++)initial_rain32g(extra->initial[i],i,seed);
    for(unsigned i=0;i<R32_G;i++){
        Water basin={0},orbit=ring_start32(i<2?0x0039u:0x00b5u,16);
        memcpy(r->line,extra->initial[i],sizeof(r->line));
        for(unsigned t=0;t<R32_TICKS;t++){
            if(!(t&63u)&&guard())return 2;
            extra->orbit[i][t]=orbit.now;
            extra->inlet[i][t]=(uint8_t)scene32(&basin,&orbit,r,sea);
            extra->basin[i][t]=basin;
        }
        for(unsigned j=0;j<2;j++)for(unsigned k=0;k<R32_RAIL;k++){
            Water w=r->line[j][k];
            if(w.now|w.ebb|w.dry)return 3;
        }
        if(!same32(orbit,ring_start32(i<2?0x0039u:0x00b5u,16)))return 4;
    }
    if(guard())return 5;
    extra->magic=0x32304752u;
    return 0;
}
