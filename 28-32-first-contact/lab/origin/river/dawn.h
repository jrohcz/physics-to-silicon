/* 28C. Only this outside routine knows the possible lengths of the day.
 * Nothing within the two water clocks receives periods or schedules. */
_Static_assert(STRETCH*2*DAY_SAMPLES<=MAX_LOG,"calendar record");
typedef struct {
    uint32_t n,period,phase,shuffled_first,index,valid;
    SkyTrial observations[STRETCH];
} SkyYear;
_Static_assert(sizeof(SkyYear)==7704,"outside weather");
static Year diary __attribute__((aligned(4096)));
static SkyYear climate_book __attribute__((aligned(4096)));
static Bank *colony;
static unsigned time_id,era;
static uint32_t policy28;
static uint8_t order28c[8],alternate28c[8];
static uint32_t seal28c(void *source,unsigned observations){
    Gauge *g=source;
    if(g->next!=observations*2*DAY_SAMPLES)return 0;
    mfence();
    uint64_t start=g->t0+(g->next+24)*BLOCK_MS*TICKS_MS;
    uint64_t now=stamp();
    return now<start?(uint32_t)((start-now)/g_tsc_mhz):0;
}
static void calendar_sky(Gauge *g,unsigned qualify){
    const unsigned available[4]={24,36,48,60};
    uint32_t lottery=hardware_draw();
    SkyYear *log=&climate_book;
    log->valid=lottery!=0;
    if(!lottery)lottery=1;
    unsigned p=24;unsigned first=0;
    if(qualify){log->index=0xffffffffu;}
    else{
        if(!(era&7u)){
            for(unsigned k=0;k<8;k++){order28c[k]=(uint8_t)(k%4);alternate28c[k]=(uint8_t)(k%2);}
            shuffle28(order28c,8,&lottery);shuffle28(alternate28c,8,&lottery);
        }
        p=available[order28c[era&7u]];
        first=alternate28c[era&7u];
        log->index=era++;
    }
    unsigned offset=draw(&lottery)%p;
    log->period=p;log->phase=offset;log->shuffled_first=first;
    unsigned length=length28c(qualify);
    log->n=length*2;
    unsigned count=0;
    for(unsigned part=0;part<2;part++){
        uint8_t active[CYCLES*2];
        for(unsigned j=0;j<2*length;j++)active[j]=(uint8_t)((j+offset)%p<p/2);
        if(first!=part){
            shuffle28(active,length,&lottery);
            shuffle28(active+length,length,&lottery);
        }
        for(unsigned j=0;j<2*length;j++){
            unsigned preference=draw(&lottery)&1u;
            int32_t a=climate(g);
            unsigned one=active[j]?((unsigned)(a>0)==preference):preference;
            gesture(g,one);
            int32_t b=climate(g);
            unsigned two=active[j]?((unsigned)(b>0)==preference):preference;
            gesture(g,two);
            log->observations[count++]=(SkyTrial){(int16_t)a,(int16_t)b,active[j],
                (uint8_t)preference,(uint8_t)one,(uint8_t)two};
        }
    }
}
