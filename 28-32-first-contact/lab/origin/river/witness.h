/* 28B. Actual schedule, public clock, independent hardware weather. */
_Static_assert(QUESTIONS*3*DAY_SAMPLES<=MAX_LOG,"log space");
typedef struct {
    int16_t local1,local2;
    uint8_t active,preference,first,second;
} SkyTrial;
typedef struct {
    uint32_t n,sign,index,valid;
    SkyTrial observations[QUESTIONS];
} SkyBook;
_Static_assert(sizeof(SkyBook)==5072,"weather report");
static Village village __attribute__((aligned(4096)));
static SkyBook weather_report __attribute__((aligned(4096)));
static uint32_t modes_seen,sign_count;
static uint8_t signs[16];
static unsigned founder;
static void rest_half_day(Gauge *g){
    for(int k=0;k<24;k++)step25(g,0);
}
static int32_t tomorrow(void *clock,unsigned t,Trial28 *q){
    Gauge *g=clock;
    if(g->next!=(3*t+2)*DAY_SAMPLES){g->reason=7;return 0;}
    /* Earliest external response is 75 ms into the second half.
     * Lower bound to it: the lead to the START of that half. */
    mfence();
    uint64_t latest=g->t0+(g->next+24)*BLOCK_MS*TICKS_MS;
    uint64_t done=stamp();
    q->lead_us=done<latest?(uint32_t)((latest-done)/g_tsc_mhz):0;
    rest_half_day(g);
    return climate(g);
}
static void run_sky(Gauge *g,unsigned pilot_run){
    SkyBook *book=&weather_report;
    uint32_t lottery=hardware_draw();
    book->n=count28b(pilot_run);
    book->valid=lottery!=0;
    if(!lottery)lottery=1;
    if(pilot_run){
        book->index=0xffffffffu;
        book->sign=draw(&lottery)&1u;
    }else{
        if(!(sign_count&15u)){
            for(unsigned k=0;k<16;k++)signs[k]=(uint8_t)(k&1u);
            shuffle28(signs,16,&lottery);
        }
        book->index=sign_count;
        book->sign=signs[sign_count&15u];
        sign_count++;
    }
    for(unsigned base=0;base<book->n;base+=8){
        uint8_t labels[8]={0,1,2,3,0,1,2,3};
        shuffle28(labels,8,&lottery);
        for(unsigned j=0;j<8;j++){
            unsigned active=labels[j]>>1, preference=labels[j]&1u;
            int32_t a=climate(g);
            unsigned one=active?((unsigned)(a>0)==preference):preference;
            gesture(g,one);
            int32_t b=climate(g);
            unsigned two=active?((unsigned)(b>0)==preference):preference;
            gesture(g,two);
            rest_half_day(g);
            gesture(g,active==book->sign);
            book->observations[base+j]=(SkyTrial){(int16_t)a,(int16_t)b,
                  (uint8_t)active,(uint8_t)preference,(uint8_t)one,(uint8_t)two};
        }
    }
}
static Past32 *evidence32;
static uint32_t proof_id;
static int check_heat(void){return (int)limit(core_sample(),package_sample());}
