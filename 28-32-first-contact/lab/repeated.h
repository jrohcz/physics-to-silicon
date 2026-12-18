/* 32D. Only the directions in the previously chosen vocabulary and the
 * observation times are fixed. Search in order of length and then letters.
 * A program must keep four distinct stable outputs under either operation:
 * wait one arbitrary tick, or perform the entire reading once more. */
#define CAP_D 128u
#define RUN_D 250000u
#define LAST_D 8192u
typedef struct {
    Water w;
    uint8_t owner,wait,read,reply;
    uint32_t pad;
} StateD;
typedef struct {uint8_t gap,before,after,reply;} VisitD;
typedef struct {
    uint32_t magic,length,word,n,lo,hi,run,seed;
    uint64_t ticks;
    uint32_t tried,capped;
    uint32_t counts[17],first[16],pad;
    StateD states[CAP_D];
    uint8_t final[LAST_D];
    VisitD visit[4][RUN_D];
} ProofD;
_Static_assert(sizeof(StateD)==32 && sizeof(VisitD)==4 && sizeof(ProofD)==4012472,"32D bytes");
static inline unsigned measure_d(Water *w,uint64_t sea,unsigned code,unsigned n,unsigned lo,unsigned hi){
    while(n)letter32(w,sea,(code>>(--n))&1u?hi:lo);
    silence(w,sea,3);
    unsigned one=(w->now&BAY32)!=0;
    silence(w,sea,4);
    return 2u*one+((w->now&BAY32)!=0);
}
static unsigned insert_d(ProofD *d,Water w,unsigned m,unsigned start){
    for(unsigned j=start;j<d->n;j++)if(same32(w,d->states[j].w))return j;
    if(d->n==CAP_D)return CAP_D;
    unsigned k=d->n++;
    d->states[k]=(StateD){w,(uint8_t)m,0,0,0,0};
    return k;
}
static int close_d(ProofD *d,const Water *from,uint64_t sea,int (*guard)(void)){
    d->n=0;
    /* Reject inconsistent initial phases before exploring any extensions. */
    unsigned signatures=0;
    for(unsigned m=0;m<4;m++){
        Water v=from[m];unsigned first=4;
        for(unsigned t=0;t<4;t++){
            Water q=v;
            unsigned reply=measure_d(&q,sea,d->word,d->length,d->lo,d->hi);
            if(t && reply!=first)return 0;
            first=reply;
            advance(&v,sea,0);
        }
        signatures|=1u<<first;
    }
    if(signatures!=15)return 0;
    unsigned used=0;
    for(unsigned j=0;j<4;j++){
        unsigned start=d->n;
        if(insert_d(d,from[j],j,start)==CAP_D){d->capped++;return 0;}
        unsigned code=4;
        for(unsigned i=start;i<d->n;i++){
            if(!(i&15u) && guard())return -1;
            StateD *s=d->states+i;
            Water w=s->w;
            unsigned answer=measure_d(&w,sea,d->word,d->length,d->lo,d->hi);
            if(code==4){
                if(used&(1u<<answer))return 0;
                used|=1u<<answer;code=answer;
            }else if(code!=answer)return 0;
            Water other=s->w;advance(&other,sea,0);
            unsigned skip=insert_d(d,other,j,start);
            unsigned look=insert_d(d,w,j,start);
            if(skip>=CAP_D || look>=CAP_D){d->capped++;return 0;}
            s->wait=(uint8_t)skip;s->read=(uint8_t)look;s->reply=(uint8_t)answer;
        }
    }
    return used==15;
}
static unsigned identify_d(const ProofD *d,Water w){
    for(unsigned i=0;i<d->n;i++)if(same32(d->states[i].w,w))return i;
    return CAP_D;
}
static unsigned terminal_d(const ProofD *d,uint64_t sea,unsigned word){
    unsigned yes=0,no=0;
    for(unsigned i=0;i<d->n;i++){
        Water w=d->states[i].w;
        for(int j=12;j>=0;j--)letter32(&w,sea,(word>>j)&1u?d->hi:d->lo);
        silence(&w,sea,5);
        unsigned flag=1u<<d->states[i].owner;
        if(w.now&BAY32)yes|=flag;else no|=flag;
        if(yes&no)return 16;
    }
    return yes;
}
static int repeated_d(ProofD *d,uint64_t sea,unsigned lo,unsigned hi,uint32_t seed,int (*guard)(void)){
    if(!seed || !legal(sea,lo) || !legal(sea,hi) || !legal(sea,91) || !legal(sea,26) || guard())return 1;
    memset(d,0,184+CAP_D*32+LAST_D);
    d->lo=lo;d->hi=hi;d->run=RUN_D;d->seed=seed;
    Water from[4];
    for(unsigned j=0;j<4;j++)from[j]=past54(sea,j);
    int ok=0;
    for(unsigned n=1;n<=12 && !ok;n++)for(unsigned code=0;code<(1u<<n);code++){
        if(!(code&15u) && guard())return 2;
        d->tried++;d->length=n;d->word=code;
        ok=close_d(d,from,sea,guard);
        if(ok<0)return 3;
        if(ok)break;
    }
    if(!ok)return 4;
    memset(d->states+d->n,0,(CAP_D-d->n)*sizeof(StateD));
    for(unsigned j=0;j<LAST_D;j++){
        if(!(j&15u) && guard())return 5;
        unsigned outcome=terminal_d(d,sea,j);
        d->final[j]=(uint8_t)outcome;
        if(!d->counts[outcome]++ && outcome<16)d->first[outcome]=j;
    }
    /* Deliberately evolve real fields every time. The table is used for
     * identifying snapshots in the log only. No jump via table or restore. */
    for(unsigned j=0;j<4;j++){
        Water w=from[j];
        for(unsigned k=0;k<RUN_D;k++){
            if(!(k&63u) && guard())return 6;
            unsigned idle=draw(&seed)&255u;
            silence(&w,sea,idle);
            unsigned before=identify_d(d,w);
            unsigned answer=measure_d(&w,sea,d->word,d->length,d->lo,d->hi);
            unsigned after_id=identify_d(d,w);
            d->ticks+=idle+2*d->length+7u;
            d->visit[j][k]=(VisitD){(uint8_t)idle,(uint8_t)before,(uint8_t)after_id,(uint8_t)answer};
        }
    }
    if(guard())return 7;
    d->magic=0x32304452u;
    return 0;
}
