/* A sealed bank of wet states. Main series laws are drawn only when the
 * remote core is launched into the first actual lesson. */
typedef struct {
    uint32_t n,index,law,live_first,valid,pad;
    Day day[WEATHER_E];
} OutsideE;
_Static_assert(sizeof(OutsideE)==2072,"sky E");
static PastE *museum;
static AlphabetE *alphabet;
static ChronicleE *school;
static OutsideE *stranger;
static uint32_t seal_id,lesson_id,counter_e,other_counter_e;
static uint8_t laws_e[16],which_e[16];
static int prepare_e(PastE *p,uint64_t sea){
    for(unsigned group=0;group<FROZEN_E;group++){
        uint32_t seed=hardware_draw();
        if(!seed)return 1;
        uint8_t order[16];
        for(unsigned j=0;j<16;j++)order[j]=(uint8_t)j;
        shuffle28(order,16,&seed);
        for(unsigned j=0;j<16;j++){
            unsigned ticket=order[j];
            Water w=past54(sea,ticket&3u);
            for(unsigned k=0;k<1000000u+(ticket>>2);k++){
                if(!(k&4095u) && check_heat())return 2;
                advance(&w,sea,0);
            }
            p->old[group][j]=w;
        }
    }
    return check_heat()?3:0;
}
static uint32_t note_e(void *ctx){
    Gauge *g=ctx;
    mfence();
    return (uint32_t)((stamp()-g->t0)/g_tsc_mhz);
}
/* This routine does not use any part of the archive, the vocabulary,
 * the choice of trajectory, or the measurements of the other core. */
static void outside_e(Gauge *g,uint32_t seed,unsigned pilot_run){
    OutsideE *log=stranger;
    memset(log,0,sizeof(*log));
    uint32_t lot=hardware_draw();
    log->valid=lot!=0;
    if(!lot)lot=1;
    log->n=duration_e(pilot_run);
    if(pilot_run){
        log->index=16;
        log->law=draw(&lot)%16;
        log->live_first=draw(&lot)%2;
    }else{
        if(!other_counter_e){
            for(unsigned k=0;k<16;k++){laws_e[k]=(uint8_t)k;which_e[k]=(uint8_t)(k%2);}
            shuffle28(laws_e,16,&lot);shuffle28(which_e,16,&lot);
        }
        unsigned j=other_counter_e++;
        log->index=j;
        log->law=laws_e[j&15];log->live_first=which_e[j&15];
    }
    unsigned n=log->n/2;
    uint8_t sham[128];
    for(unsigned i=0;i<n;i++)sham[i]=(uint8_t)(i%2);
    shuffle28(sham,n,&lot);
    for(unsigned part=0;part<2;part++){
        uint8_t winds[128];
        winds_e(winds,seed,part,n);
        unsigned live=(log->live_first!=part);
        for(unsigned j=0;j<n;j++){
            int32_t d=climate(g);
            unsigned response=live?((unsigned)(d>0)==((log->law>>winds[j])&1u)):sham[j];
            gesture(g,response);
            log->day[part*n+j]=(Day){winds[j],255,(uint8_t)live,(uint8_t)response,d};
        }
    }
}
