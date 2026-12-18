/* E32. Local physics is advance() in wave.h. The scoring and search
 * routines below live outside the water. Nothing in advance, arrive or
 * after receives a label, a weather history or a score. */
#define WEST32 (1ull<<1)
#define EAST32 (1ull<<5)
#define BAY32 (1ull<<59)
#define FIXED32 (WEST32|EAST32|BAY32)
#define FAMILIES 128u
#define STEPS32 16384u
#define ROCKS32 15u
#define UNIT32 4096u
static inline uint64_t low(uint64_t a){return a&-a;}
static inline unsigned where(uint64_t a){return (unsigned)__builtin_ctzll(a);}
/* Edges in canonical order. Edge e starts at e mod 64 and extends to
 * the east for e<64, to the south otherwise. Some edges do not exist. */
static inline uint64_t edges(uint64_t sea,unsigned vertical){
    unsigned gap=vertical?8:1;
    uint64_t room=vertical?0x00ffffffffffffffull:0x7f7f7f7f7f7f7f7full;
    return (sea^(sea>>gap)) & room & ~FIXED32 & ~(FIXED32>>gap);
}
static inline uint64_t pair32(unsigned e){
    uint64_t bit=1ull<<(e&63u);
    return bit|(bit<<(e<64?1:8));
}
static inline int legal(uint64_t sea,unsigned e){
    return e<128 && ((edges(sea,e>>6)>>(e&63u))&1u);
}
static inline Water arrive(uint64_t sea,uint64_t first,uint64_t second){
    Water w={0};
    for(unsigned t=0;t<=10;t++)
        advance(&w,sea,t==0?first:t==4?second:0);
    return w;
}
static inline Water initial32(uint64_t sea,unsigned weather){
    return arrive(sea,(weather&1u)?EAST32:WEST32,(weather&2u)?EAST32:WEST32);
}
static inline Water after(Water w,uint64_t sea,uint64_t move){
    /* A rock covers water at the destination. Water wells up in its
     * former place. The other cells follow exactly the same rule. */
    sea^=move;
    w.now&=sea; w.ebb&=sea; w.dry&=sea;
    advance(&w,sea,move&sea);
    for(unsigned t=12;t<=19;t++)advance(&w,sea,0);
    return w;
}
static inline unsigned landed(Water w,uint64_t sea,unsigned e){
    return (after(w,sea,pair32(e)).now&BAY32)!=0;
}
static inline unsigned repertoire(uint64_t sea,uint8_t *map){
    Water states[4];
    for(unsigned j=0;j<4;j++)states[j]=initial32(sea,j);
    unsigned seen[16]={0}, k=0, spare=0;
    for(unsigned d=0;d<2;d++){
        uint64_t options=edges(sea,d);
        while(options){
            uint64_t bit=low(options);options-=bit;
            uint64_t move=bit|(bit<<(d?8:1));
            unsigned profile=0;
            for(unsigned j=0;j<4;j++)
                profile|=(unsigned)((after(states[j],sea,move).now&BAY32)!=0)<<j;
            if(map)map[where(bit)+64*d]=(uint8_t)profile;
            unsigned prev=seen[profile]++;
            k+=(prev==0);
            spare+=prev==1?42:prev==2?18:prev==3?5:1;
        }
    }
    return k*UNIT32+spare;
}
static inline uint64_t new_coast(uint32_t *s){
    uint64_t sea=~0ull;
    for(unsigned i=0;i<ROCKS32;){
        uint64_t p=1ull<<(draw(s)&63u);
        if((p&sea) && !(p&FIXED32)){sea-=p;i++;}
    }
    return sea;
}
static inline unsigned propose32(uint64_t sea,uint32_t *s){
    for(;;){
        uint32_t w=draw(s);
        unsigned e=(w&63u)|((w>>1)&64u);
        if(legal(sea,e))return e;
    }
}
typedef struct {
    uint64_t origin,best,first,final,checksum;
    uint32_t seed,start_score,best_score,first_at,best_at,accepted;
} Record32;
_Static_assert(sizeof(Record32)==64,"family result");
typedef struct {
    Record32 family[FAMILIES][3];
    uint64_t sea;
    uint32_t chosen,which_step;
    uint8_t history[STEPS32];
} Census;
_Static_assert(sizeof(Census)==40976,"census result");
typedef struct {
    Record32 *record;
    uint64_t sea;
    uint32_t mode,s,score,attempt;
} Search32;
static void birth32(Search32 *r,Census *all,unsigned family,unsigned mode){
    uint32_t s=0x3200c311u+0x9e3779b9u*family;
    uint64_t sea=new_coast(&s);
    uint32_t score=repertoire(sea,NULL);
    Record32 *p=&all->family[family][mode];
    *p=(Record32){.origin=sea,.best=sea,.final=sea,.seed=0x3200c311u+0x9e3779b9u*family,
                  .start_score=score,.best_score=score,.first_at=0xffffffffu};
    if(score/UNIT32==16){p->first_at=0;p->first=sea;}
    *r=(Search32){.record=p,.sea=sea,.mode=mode,.s=s,.score=score};
}
static void try32(Search32 *r,uint8_t *diary) {
    Record32 *p=r->record;
    unsigned edge=0;
    uint64_t next;
    if(r->mode==2)next=new_coast(&r->s);
    else {edge=propose32(r->sea,&r->s);next=r->sea^pair32(edge);}
    uint32_t score=repertoire(next,NULL);
    unsigned accept=r->mode || score>=r->score || (draw(&r->s)%100)<2u;
    if(diary)diary[r->attempt]=(uint8_t)(edge|(accept?0:128u));
    r->attempt++;
    if(accept){
        p->accepted++;r->sea=next;r->score=score;
    }
    p->checksum=p->checksum*0x9e3779b185ebca87ull+(next^score);
    p->final=r->sea;
    if(score>p->best_score){p->best_score=score;p->best=next;p->best_at=r->attempt;}
    if(score/UNIT32==16 && !p->first){
        p->first_at=r->attempt;p->first=next;
    }
}
static void keep32(Census *all,unsigned family,unsigned mode){
    const Record32 *p=&all->family[family][mode];
    if(mode==0 && !all->sea && p->first){
        all->sea=p->first;
        all->chosen=family;
        all->which_step=p->first_at;
    }
}
static inline uint8_t *diary32(Census *all,unsigned mode) {
    return (!mode && !all->sea)?all->history:NULL;
}
