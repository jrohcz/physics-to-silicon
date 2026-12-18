/* Thermal physics for the closed duet. These helpers are deliberately
 * local. The only measurement steering the contestants is sum_core. */
_Static_assert(MAX_DAYS*DAY_SAMPLES<=MAX_LOG,"calendar fits");
static void gesture(Gauge *g,unsigned early){
    for(unsigned k=0;k<24;k++){
        unsigned start=early?3:15;
        step25(g,k>=start && k<start+3);
    }
}
static int32_t climate(Gauge *g){
    unsigned n=g->next;
    for(unsigned j=0;j<24;j++)step25(g,0);
    int32_t delta=0;
    for(unsigned j=0;j<3;j++)
        delta+=(int32_t)g->log[n+16+j].sum_core-(int32_t)g->log[n+4+j].sum_core;
    return delta;
}
static int32_t shore_day(void *clock,unsigned day,unsigned early){
    Gauge *g=clock;
    if(g->next!=day*DAY_SAMPLES){g->reason=7;return 0;}
    gesture(g,early);
    return climate(g);
}
static Account continent __attribute__((aligned(4096)));
static Account sky __attribute__((aligned(4096)));
static uint64_t inherited;
static uint32_t public_salt;
static unsigned short_run;
static uint32_t contact_id;
static uint8_t deck[16];
static unsigned dealt;
static uint32_t hardware_draw(void){
    if(!(cp(1,0).c&(1u<<30)))return 0;
    for(unsigned j=0;j<32;j++){
        uint32_t v;
        unsigned char ok;
        __asm__ volatile ("rdrand %0; setc %1":"=r"(v),"=qm"(ok)::"cc");
        if(ok && v)return v;
        __asm__ volatile("pause");
    }
    return 0;
}
/* Executed only by the second physical core. The first core learns
 * neither the future deck nor the current rule while competing. */
static void visitor28(Gauge *g,uint32_t seed,unsigned pilot_run){
    unsigned rule=0;
    sky.half=half28(pilot_run);
    if(pilot_run){
        uint32_t v=hardware_draw();
        rule=v&15u;sky.detail=v!=0;sky.two=0xffffffffu;
    }else{
        if(!(dealt&15u)){
            uint32_t v=hardware_draw();
            sky.detail=v!=0;
            if(!v)v=1;
            for(unsigned k=0;k<16;k++)deck[k]=(uint8_t)k;
            shuffle28(deck,16,&v);
        }
        sky.two=dealt;
        rule=deck[dealt&15u];
        dealt++;
    }
    sky.one=rule;
    unsigned d=0;
    for(unsigned part=0;part<2;part++){
        uint8_t wind[452];
        winds28(wind,seed,part,pilot_run);
        for(unsigned j=0;j<sky.half;j++){
            int32_t here_delta=climate(g);
            unsigned accepted=((rule>>wind[j])&1u)==(unsigned)(here_delta>0);
            unsigned early=part?sky.day[j].early:accepted;
            gesture(g,early);
            sky.day[d++]=(Day){wind[j],255,(uint8_t)(7+part),(uint8_t)early,here_delta};
        }
    }
}
static void prepare28(void){
    /* Recreate the first E32 find, not a table of how to respond. */
    static const unsigned i=6;
    Census *local=arena_alloc(sizeof(Census),4096);
    Search32 r;
    birth32(&r,local,i,0);
    for(unsigned k=0;k<367;k++)try32(&r,NULL);
    if(r.record->first_at==367 && r.record->first==r.sea)inherited=r.sea;
}
