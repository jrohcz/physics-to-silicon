/* E32E. Playback has only the wet field, an immutable map and the rhythm.
 * No table of pasts or outputs is consulted while evolving the surface. */
#define CODES_E 400400u
#define STREAK_E 65536u
#define ALL_E 16384u
#define NO_CODE 0xffffu
#define COPY_E 27u
typedef struct {
    Water water[5];
    uint8_t gap[5],bit[5],pad[6];
} ProgramE;
typedef struct {
    Water water;
    uint32_t word;
    uint8_t gap,bit,pad[2];
} NextE;
typedef struct {
    uint32_t magic,n,admitted,functions,meanings,readings,span,seed;
    uint64_t ticks;
    Water prepared[4],settled[4];
    uint32_t single[256],read[16],both[4096];
    uint8_t len[256],path[256][4];
    uint16_t code[CODES_E];
    ProgramE program[ALL_E];
    NextE stream[STREAK_E];
} RegisterE;
_Static_assert(sizeof(ProgramE)==136 && sizeof(NextE)==32,"river record");
_Static_assert(sizeof(RegisterE)==232+4*(256+16+4096)+1280+2*CODES_E+136*ALL_E+32*STREAK_E,"register trace");
typedef struct {
    Water seen[2048];
    uint8_t outcome[2048];
    uint32_t n;
} PoolE;
static inline void pulse_e(Water *w,uint64_t sea,const char *s){
    for(;*s;s++){
        if(*s=='.')advance(w,sea,0);
        else letter32(w,sea,*s=='L'?26:91);
    }
}
static void enter_e(Water *w,uint64_t sea){
    pulse_e(w,sea,"LLDLLLLLDLLD.......LLDLLLLLDLLD........DD.LLL.D");
    silence(w,sea,31);
}
static inline void settle_e(Water *w,uint64_t sea){
    pulse_e(w,sea,"L..L..L.L");
    silence(w,sea,33);
}
__attribute__((noinline))
static unsigned rhythm32e(Water *w,uint64_t sea,uint32_t rhythm){
    settle_e(w,sea);
    for(int k=30;k>=0;k-=2){
        unsigned c=(rhythm>>k)&3u;
        if(!c)advance(w,sea,0);
        else letter32(w,sea,c==1?26:91);
    }
    unsigned answer=!!(w->now&BAY32);
    silence(w,sea,31);
    return answer;
}
static unsigned identify_e(Water w,uint64_t sea,const Water *ref,PoolE *cache){
    for(unsigned i=0;i<cache->n;i++)if(same32(w,cache->seen[i]))return cache->outcome[i];
    Water p=w;
    unsigned cls=4;
    for(unsigned phase=0;phase<32;phase++){
        Water v=p;
        settle_e(&v,sea);
        unsigned j=0;
        while(j<4 && !same32(v,ref[j]))j++;
        if(j>=4 || (phase && j!=cls)){cls=4;break;}
        cls=j;
        advance(&p,sea,0);
        if(same32(w,p))break;
        if(phase==31)cls=4;
    }
    if(cache->n<2048){
        unsigned k=cache->n++;
        cache->seen[k]=w;
        cache->outcome[k]=(uint8_t)cls;
    }
    return cls;
}
typedef struct {
    RegisterE *out;
    PoolE *cache;
    uint64_t sea;
    int (*guard)(void);
} DigE;
static int measure_e(DigE *src,uint32_t word){
    RegisterE *r=src->out;
    if(r->n>=CODES_E || (!(r->n&511u) && src->guard()))return 1;
    unsigned i=r->n++,id=0,bits=0;
    r->code[i]=NO_CODE;
    for(unsigned k=0;k<4;k++){
        Water w=r->prepared[k];
        unsigned b=rhythm32e(&w,src->sea,word);
        unsigned m=identify_e(w,src->sea,r->settled,src->cache);
        if(m>=4)return 0;
        id=id*4+m;
        bits=bits*2+b;
    }
    r->admitted++;
    unsigned key=id*16+bits;
    r->code[i]=(uint16_t)key;
    if(!r->single[id]){r->single[id]=word;r->functions++;}
    if(!r->both[key]){r->both[key]=word;r->meanings++;}
    if(id==COPY_E && !r->read[bits]){r->read[bits]=word;r->readings++;}
    return 0;
}
static int enumerate_e(DigE *src,unsigned w,unsigned left,unsigned down,uint32_t prefix){
    if(!(w+left+down))return measure_e(src,prefix);
    if(w && enumerate_e(src,w-1,left,down,prefix*4))return 1;
    if(left && enumerate_e(src,w,left-1,down,prefix*4+1))return 1;
    if(down && enumerate_e(src,w,left,down-1,prefix*4+2))return 1;
    return 0;
}
static inline unsigned change_e(unsigned f,unsigned x){return (f>>(6-2*x))&3u;}
static unsigned compose_e(unsigned a,unsigned b){
    unsigned z=0;
    for(unsigned x=0;x<4;x++)z=4*z+change_e(b,change_e(a,x));
    return z;
}
static int routes_e(RegisterE *r){
    uint8_t queue[256],used[256]={0};
    unsigned n=1;
    used[COPY_E]=1;queue[0]=COPY_E;
    memset(r->path,COPY_E,sizeof(r->path));
    for(unsigned i=0;i<n;i++){
        unsigned a=queue[i];
        if(r->len[a]==4)continue;
        for(unsigned b=0;b<256;b++)if(r->single[b]){
            unsigned c=compose_e(a,b);
            if(used[c])continue;
            used[c]=1;
            queue[n++]=(uint8_t)c;
            memcpy(r->path[c],r->path[a],4);
            r->path[c][r->len[a]]=(uint8_t)b;
            r->len[c]=(uint8_t)(r->len[a]+1);
        }
    }
    r->span=n;
    return n==256?0:1;
}
/* Water is advanced even during every optional delay. No execution by
 * transition table. Each recorded boundary is the full evolving field. */
static int build_e(RegisterE *r,PoolE *cache,uint64_t sea,uint32_t seed,int (*guard)(void)){
    if(!seed || !legal(sea,26) || !legal(sea,91) || guard())return 1;
    memset(r,0,sizeof(*r));cache->n=0;
    r->seed=seed;
    for(unsigned j=0;j<4;j++){
        Water w=past54(sea,j);
        enter_e(&w,sea);r->prepared[j]=w;
        settle_e(&w,sea);r->settled[j]=w;
        for(unsigned k=0;k<j;k++)if(same32(w,r->settled[k]))return 2;
    }
    for(unsigned j=0;j<4;j++)if(identify_e(r->prepared[j],sea,r->settled,cache)!=j)return 3;
    DigE src={r,cache,sea,guard};
    if(enumerate_e(&src,9,4,3,0) || r->n!=CODES_E || guard())return 4;
    if(r->readings!=16 || routes_e(r))return 5;
    for(unsigned i=0;i<ALL_E;i++){
        if(!(i&63u) && guard())return 6;
        ProgramE *p=r->program+i;
        unsigned question=(i>>2)&15u,transform=i>>6;
        Water w=past54(sea,i&3u);enter_e(&w,sea);
        for(unsigned j=0;j<5;j++){
            unsigned gap=draw(&seed)&255u;
            p->gap[j]=(uint8_t)gap;
            silence(&w,sea,gap);
            uint32_t word=j?r->single[r->path[transform][j-1]]:r->read[question];
            p->bit[j]=(uint8_t)rhythm32e(&w,sea,word);
            p->water[j]=w;
            r->ticks+=gap+100;
        }
    }
    Water w=past54(sea,0);enter_e(&w,sea);
    uint8_t alphabet[256];unsigned count=0;
    for(unsigned j=0;j<256;j++)if(r->single[j])alphabet[count++]=(uint8_t)j;
    if(!count)return 7;
    for(unsigned i=0;i<STREAK_E;i++){
        if(!(i&127u) && guard())return 8;
        NextE *item=r->stream+i;
        uint32_t word=(draw(&seed)&1u)?r->single[alphabet[draw(&seed)%count]]:r->read[draw(&seed)&15u];
        unsigned gap=draw(&seed)&255u;
        silence(&w,sea,gap);
        item->word=word;item->gap=(uint8_t)gap;
        item->bit=(uint8_t)rhythm32e(&w,sea,word);
        item->water=w;
        r->ticks+=gap+100;
    }
    if(guard())return 9;
    r->magic=0x32304552u;
    return 0;
}
