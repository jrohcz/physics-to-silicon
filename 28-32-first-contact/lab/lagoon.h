/* 28C. The growth function knows no possible lengths of the outside
 * cycle. Each inner forecast is read from the movement of water. */
#define MAX_SPRINGS 384u
#define CYCLES 240u
#define STRETCH (4*CYCLES)
typedef struct {
    Water w;
    uint64_t sea;
    uint32_t movement,input,age;
} Spring;
typedef struct {
    Spring start[MAX_SPRINGS];
    Water shallow[MAX_SPRINGS];
    Water deep[MAX_SPRINGS][MAX_SPRINGS];
    uint16_t agreement[MAX_SPRINGS][MAX_SPRINGS];
    unsigned n;
} Bank;
typedef struct {
    uint32_t first,second,score,lead_us;
    Water top,bottom;
    uint8_t predictions[CYCLES];
} Outlook;
typedef struct {
    int16_t rain[2];
    uint8_t wind,a,b,read;
} TwoDays;
typedef struct {
    uint32_t half,n,policy,valid;
    Outlook future[2];
    TwoDays rows[STRETCH];
} Year;
_Static_assert(sizeof(Outlook)==304 && sizeof(Year)==8304,"diary format");
static void cultivate(Bank *p,uint64_t sea){
    p->n=0;
    for(unsigned e=0;e<128;e++){
        if(!legal(sea,e))continue;
        for(unsigned j=0;j<4;j++){
            uint64_t river=sea^pair32(e);
            Water w=after(initial32(sea,j),sea,pair32(e));
            for(unsigned age=20;age<=111;age++){
                advance(&w,river,0);
                if(age<96 || !(w.now|w.ebb|w.dry))continue;
                int present_already=0;
                for(unsigned h=0;h<p->n;h++){
                    if(river==p->start[h].sea && same32(p->start[h].w,w)){present_already=1;break;}
                }
                if(!present_already){
                    if(p->n==MAX_SPRINGS){p->n=0;return;}
                    p->start[p->n++]=(Spring){w,river,e,j,age};
                }
            }
        }
    }
}
static void begin_year(Bank *p){
    for(unsigned a=0;a<p->n;a++){
        p->shallow[a]=p->start[a].w;
        for(unsigned b=0;b<p->n;b++){
            p->deep[a][b]=p->start[b].w;
            p->agreement[a][b]=0;
        }
    }
}
static inline uint8_t wet_now(Water w){
    return ((w.now|w.ebb|w.dry)&BAY32)!=0;
}
/* Realized state already determines the forecast when the observation
 * arrives. No observation ever changes how a wave propagates. */
static void day_of_water(Bank *p,unsigned observation){
    for(unsigned i=0;i<p->n;i++){
        Water *w=p->deep[i];
        uint16_t *rank=p->agreement[i];
        const int push=(p->shallow[i].now&BAY32)!=0;
        for(unsigned j=0;j<p->n;j++){
            rank[j]+=(wet_now(w[j])==observation);
            if(push)advance(&w[j],p->start[j].sea,0);
        }
        advance(p->shallow+i,p->start[i].sea,0);
    }
}
static void freeze(Bank *p,Outlook *o,unsigned length){
    unsigned best_i=0,best_j=0,score=0;
    for(unsigned i=0;i<p->n;i++)for(unsigned j=0;j<p->n;j++){
        if(p->agreement[i][j]>score){score=p->agreement[i][j];best_i=i;best_j=j;}
    }
    o->score=score;o->first=best_i;o->second=best_j;
    o->top=p->shallow[best_i];o->bottom=p->deep[best_i][best_j];
    Water a=o->top,b=o->bottom;
    for(unsigned j=0;j<CYCLES;j++){
        o->predictions[j]=j<length?wet_now(b):0;
        if(a.now&BAY32)advance(&b,p->start[best_j].sea,0);
        advance(&a,p->start[best_i].sea,0);
    }
}
static unsigned length28c(unsigned qualify){return qualify?20:CYCLES;}
typedef uint32_t (*Commit28)(void *,unsigned);
static void watch28c(Year *year,Bank *p,uint64_t sea,uint32_t policy,uint32_t seed,
                     unsigned qualify,Action28 attempt,Commit28 sealed,void *clock){
    uint8_t base=(uint8_t)policy,question=(uint8_t)(policy>>8),reader=(uint8_t)(policy>>16);
    year->valid=0;
    year->policy=policy;
    year->half=2*length28c(qualify);
    year->n=p->n;
    if(!p->n || !legal(sea,base) || !legal(sea,question) || !legal(sea,reader))return;
    unsigned count=0;
    for(unsigned part=0;part<2;part++){
        begin_year(p);
        uint32_t s=mixed28(seed,0,0x68d9531bu);
        uint8_t winds[4];
        Outlook *o=year->future+part;
        for(unsigned j=0;j<year->half;j++){
            if(j%4==0){
                for(unsigned i=0;i<4;i++)winds[i]=(uint8_t)i;
                shuffle28(winds,4,&s);
            }
            TwoDays *record=&year->rows[count];
            record->wind=winds[j%4];
            Water w=initial32(sea,record->wind);
            record->a=(uint8_t)landed(w,sea,base);
            record->b=(uint8_t)landed(w,sea,question);
            record->rain[0]=(int16_t)attempt(clock,count*2,record->a);
            record->rain[1]=(int16_t)attempt(clock,count*2+1,record->b);
            w=arrive(sea,record->rain[0]>0?EAST32:WEST32,record->rain[1]>0?EAST32:WEST32);
            record->read=(uint8_t)landed(w,sea,reader);
            count++;
            if(j<year->half/2)day_of_water(p,record->read);
            if(j+1==year->half/2){
                freeze(p,o,year->half/2);
                __asm__ volatile("":::"memory");
                o->lead_us=sealed(clock,count);
            }
        }
    }
    year->valid=count==2*year->half;
}
