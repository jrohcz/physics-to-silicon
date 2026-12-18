/* 28E. What the current climate teaches about an older water state.
 * This module is shared with the host's local-temperature-only replay. */
#define CAND_E 16u
#define HISTORY_E 16u
#define FROZEN_E 34u
#define WEATHER_E 256u
typedef struct {
    uint32_t lo,hi,width,delay;
    uint16_t ways[CAND_E]; /* numerical order, no truth table labels */
} AlphabetE;
typedef struct {Water old[FROZEN_E][HISTORY_E];} PastE;
typedef struct {
    uint32_t winner,score,committed,read,answers,pad;
    Water last[HISTORY_E];
} ChamberE;
typedef struct {
    uint16_t word;
    uint8_t wind,age;
    int32_t delta;
    uint8_t early,score;
    uint16_t reserved;
} PracticeE;
typedef struct {
    uint32_t n,index,valid,pad;
    ChamberE learned[2];
    PracticeE days[WEATHER_E];
} ChronicleE;
_Static_assert(sizeof(AlphabetE)==48 && sizeof(PastE)==13056,"old water");
_Static_assert(sizeof(ChamberE)==408 && sizeof(PracticeE)==12 && sizeof(ChronicleE)==3904,"learning");
static unsigned duration_e(unsigned pilot_run){return pilot_run?64u:256u;}
static void winds_e(uint8_t *winds,uint32_t seed,unsigned part,unsigned count){
    uint32_t s=mixed28(seed,part,0x195d2eb7u);
    for(unsigned j=0;j<count;j+=8){
        uint8_t v[]={0,1,2,3,0,1,2,3};shuffle28(v,8,&s);
        memcpy(winds+j,v,8);
    }
}
static void alphabet_e(AlphabetE *a,const Dictionary32 *d){
    a->lo=d->lo;a->hi=d->hi;a->width=d->width;a->delay=d->delay;
    for(unsigned i=0;i<16;i++){
        unsigned j=i;
        while(j && a->ways[j-1]>d->word[i]){
            a->ways[j]=a->ways[j-1];
            j--;
        }
        a->ways[j]=d->word[i];
    }
}
static Water play_e(uint64_t sea,const AlphabetE *a,uint16_t word,Water w){
    Water log[1+2*MAX32C+STOPS32C-1];
    unsigned n=play32c(log,sea,w,a->lo,a->hi,a->width,a->delay,word);
    return log[n-1];
}
typedef uint32_t (*MarkE)(void *);
/* The scoring function is passed no original water and no sky rule. */
__attribute__((noinline))
static void choose_e(ChronicleE *r,const AlphabetE *a,uint64_t sea,unsigned part,
                     uint32_t seed,Action28 local,void *clock){
    uint32_t selection=mixed28(seed,part,0x55861d93u);
    uint8_t order[16],winds[128];
    for(unsigned j=0;j<16;j++)order[j]=(uint8_t)j;
    shuffle28(order,16,&selection);
    unsigned count=r->n/2;
    winds_e(winds,seed,part,count);
    ChamberE *bank=&r->learned[part];
    for(unsigned j=0;j<count/8;j++){
        uint16_t word=a->ways[order[j]];
        unsigned score=0;
        for(unsigned t=0;t<8;t++){
            unsigned day=j*8+t;
            unsigned pos=part*count+day;
            unsigned wind=winds[day],age=draw(&selection)%4;
            Water sample=past54(sea,wind);
            silence(&sample,sea,age);
            Water end=play_e(sea,a,word,sample);
            unsigned early=(end.now&BAY32)!=0;
            int32_t d=local(clock,pos,early);
            score+=d>0;
            r->days[pos]=(PracticeE){word,(uint8_t)wind,(uint8_t)age,d,(uint8_t)early,(uint8_t)score,0};
        }
        if(!j || score>bank->score){bank->score=score;bank->winner=word;}
    }
}
/* Reading is earlier than the next practice round. No reading is ever
 * used to change a later word or the training score. */
__attribute__((noinline))
static void open_e(ChamberE *b,const AlphabetE *a,uint64_t sea,const Water *prior){
    for(unsigned j=0;j<HISTORY_E;j++){
        Water w=play_e(sea,a,(uint16_t)b->winner,prior[j]);
        b->last[j]=w;
        b->answers|=(uint32_t)((w.now>>59)&1u)<<j;
    }
}
static void lessons_e(ChronicleE *r,const AlphabetE *a,const PastE *p,uint64_t sea,unsigned block,
                      uint32_t seed,Action28 local,MarkE elapsed_us,void *clock){
    memset(r,0,sizeof(*r));
    r->n=duration_e(block==16);
    r->index=block;
    if(block>16)return;
    for(unsigned part=0;part<2;part++){
        ChamberE *b=&r->learned[part];
        choose_e(r,a,sea,part,seed,local,clock);
        __asm__ volatile("":::"memory");
        b->committed=elapsed_us(clock);
        open_e(b,a,sea,p->old[2*block+part]);
        __asm__ volatile("":::"memory");
        b->read=elapsed_us(clock);
    }
    r->valid=1;
}
