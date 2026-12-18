/* A late question for a piece of water whose clock origin is gone.
 * The catalogue is learned by counting distinct responses of a wet coast.
 * No table of desired words or Boolean gates is supplied to the reader. */
#define MAX32C 13u
#define STOPS32C 20u
#define PAIRS32C 49u
#define WORDS32C ((1u<<(MAX32C+1u))-2u)
typedef struct {Water w[16];} Phases32;
typedef struct {
    uint32_t magic,observations,complete,best,lo,hi,width,delay;
    uint16_t word[16];
} Dictionary32;
typedef struct {
    Dictionary32 dictionary;
    uint16_t field[PAIRS32C][WORDS32C][STOPS32C];
} Volume32;
_Static_assert(sizeof(Dictionary32)==64,"dictionary");
_Static_assert(sizeof(Volume32)==32108784,"late questions");
typedef struct {
    uint16_t seen[MAX32C][STOPS32C];
    uint16_t first[MAX32C][STOPS32C][16];
    uint64_t sea;
    unsigned e[2],pair;
    int (*guard)(void);
    Volume32 *out;
} Writer32;
static Water past54(uint64_t sea,unsigned weather){
    Water w=initial32(sea,weather);
    for(unsigned t=11;t<=54;t++){
        if(t==11 || t==24)rock(&w,&sea,91);
        else if(t==36 || t==41)rock(&w,&sea,26);
        else advance(&w,sea,0);
    }
    return w;
}
static inline void letter32(Water *w,uint64_t sea,unsigned e){
    rock(w,&sea,e);
    rock(w,&sea,e);
}
static unsigned stable32(uint16_t output){
    /* 4 adjacent bits for each initial history must be homogeneous. */
    if((output^(output>>1))&0x7777u)return 16u;
    return (output&1u)|((output>>3)&2u)|((output>>6)&4u)|((output>>9)&8u);
}
static int branches32(Writer32 *writer,const Phases32 *before,unsigned depth,unsigned prefix){
    uint64_t sea=writer->sea;
    for(unsigned b=0;b<2;b++){
        unsigned code=2*prefix+b;
        Phases32 after_letter;
        uint16_t *f=writer->out->field[writer->pair][code-2];
        for(unsigned t=0;t<STOPS32C;t++)f[t]=0;
        for(unsigned m=0;m<16;m++){
            Water w=before->w[m];
            letter32(&w,sea,writer->e[b]);
            after_letter.w[m]=w;
            for(unsigned t=0;t<STOPS32C;t++){
                f[t]|=(uint16_t)(((w.now>>59)&1u)<<m);
                advance(&w,sea,0);
            }
        }
        for(unsigned t=0;t<STOPS32C;t++){
            unsigned mask=stable32(f[t]);
            if(mask==16u)continue;
            uint16_t v=writer->seen[depth-1][t];
            if(!(v&(1u<<mask))){
                writer->first[depth-1][t][mask]=(uint16_t)(code-(1u<<depth));
                writer->seen[depth-1][t]=(uint16_t)(v|(1u<<mask));
            }
        }
        if(!(++writer->out->dictionary.observations&63u) && writer->guard())return 2;
        if(depth<MAX32C && branches32(writer,&after_letter,depth+1,code))return 2;
    }
    return 0;
}
static int read32c(Writer32 *writer,Volume32 *out,uint64_t sea,int (*guard)(void)){
    if(!legal(sea,91) || !legal(sea,26) || guard())return 1;
    Phases32 starts;
    for(unsigned m=0;m<4;m++){
        Water w=past54(sea,m);
        for(unsigned j=0;j<4;j++){
            starts.w[4*m+j]=w;
            advance(&w,sea,0);
        }
        if(!same32(w,starts.w[4*m]))return 3;
    }
    Dictionary32 *d=&out->dictionary;
    memset(d,0,sizeof(*d));
    writer->guard=guard;writer->sea=sea;writer->out=out;
    unsigned pair=0;
    for(unsigned a=0;a<128;a++)if(legal(sea,a)){
        for(unsigned b=a+1;b<128;b++)if(legal(sea,b) && (pair32(a)&pair32(b)&~sea)){
            if(pair>=PAIRS32C)return 4;
            writer->e[0]=a;writer->e[1]=b;writer->pair=pair++;
            memset(writer->seen,0,sizeof(writer->seen));
            memset(writer->first,0,sizeof(writer->first));
            if(branches32(writer,&starts,1,1))return 2;
            for(unsigned i=0;i<MAX32C;i++)for(unsigned j=0;j<STOPS32C;j++){
                unsigned k=0;
                for(unsigned hits=writer->seen[i][j];hits;hits&=hits-1)k++;
                d->complete+=(k==16);
                if(k>d->best || (k==d->best && i+1<d->width)){
                    d->best=k;d->lo=a;d->hi=b;d->width=i+1;d->delay=j;
                    memcpy(d->word,writer->first[i][j],sizeof(d->word));
                }
            }
        }
    }
    if(pair!=PAIRS32C || d->observations!=PAIRS32C*WORDS32C || guard())return 5;
    d->magic=0x32304c51u;
    return 0;
}
typedef struct {
    uint32_t weather,age,word,n;
    Water log[1+2*MAX32C+STOPS32C-1];
} Reading32;
_Static_assert(sizeof(Reading32)==1120,"single witness");
/* Only these arguments enter the physical transitions. No dictionary,
 * clock age, original inputs, target pattern, label or law lookup. */
__attribute__((noinline))
static unsigned play32c(Water *log,uint64_t sea,Water w,unsigned lo,unsigned hi,
                        unsigned length,unsigned delay,unsigned word){
    unsigned n=0;
    log[n++]=w;
    while(length){
        unsigned e=(word>>(--length))&1u?hi:lo;
        for(unsigned j=0;j<2;j++){
            rock(&w,&sea,e);
            log[n++]=w;
        }
    }
    for(unsigned j=0;j<delay;j++){
        advance(&w,sea,0);
        log[n++]=w;
    }
    return n;
}
