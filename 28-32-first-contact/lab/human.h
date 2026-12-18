/* Human phase. No calls into any client or network during these trials.
 * A local thermal margin is the only evidence for either incoming case.
 * The sender never changes any fan, clock or temperature setting. */
typedef struct {
    uint32_t first,second;
    uint8_t weather,estimate,forecast,reserved;
} Entry28d;
typedef struct {
    uint32_t mode,n,selected,score,lead_us,valid;
    Entry28d row[20];
} Meeting;
_Static_assert(sizeof(Meeting)==264,"human record");
_Static_assert(590u*40<=MAX_LOG,"log space");
static Meeting meeting;
static unsigned action28d,meeting_id;
static unsigned size28d(unsigned mode){
    return (mode==1?271u:mode==2?590u:226u)*40u;
}
static void same_heat(Gauge *g,unsigned ticks){
    for(unsigned j=0;j<ticks;j++)step25(g,(g->next&3u)==0);
}
static uint32_t sensor28d(Gauge *g){
    same_heat(g,12*40);
    uint32_t value=0;
    for(unsigned j=g->next-4*40;j<g->next;j++)value+=g->log[j].sum_core;
    return value;
}
static void commit28d(Meeting *d,uint64_t sea){
    uint8_t edges_here[128];
    unsigned n=choices28(sea,edges_here);
    if(n!=45){d->valid=0;return;}
    for(unsigned i=0;i<n;i++){
        unsigned e=edges_here[i];
        unsigned value=0;
        for(unsigned j=0;j<12;j++){
            Entry28d *m=d->row+j;
            unsigned first=landed(initial32(sea,m->weather),sea,e);
            value+=m->estimate==(first?1:2);
        }
        if(!i || value>d->score){d->score=value;d->selected=e;}
    }
    for(unsigned j=12;j<20;j++){
        Entry28d *m=d->row+j;
        m->forecast=landed(initial32(sea,m->weather),sea,d->selected)?1:2;
    }
}
static void meet28d(Gauge *g,uint64_t sea,uint32_t seed,unsigned mode){
    Meeting *d=&meeting;
    memset(d,0,sizeof(Meeting));
    d->mode=mode;d->n=mode==2?20:9;
    d->selected=255;d->valid=1;
    if(mode==3){
        /* Reject the whole first group, not only zero. The low 18 bits
         * therefore have equal multiplicities for an unbiased source. */
        uint32_t lot=0;
        for(unsigned j=0;j<8;j++){
            lot=hardware_draw();
            if(lot>=262144u)break;
        }
        if(lot<262144u || !legal(sea,91)){d->valid=0;return;}
        d->selected=91;
        for(unsigned j=0;j<9;j++){
            Entry28d *m=d->row+j;
            m->weather=(lot>>(2*j))&3u;
            m->forecast=landed(initial32(sea,m->weather),sea,91)?1:2;
        }
        for(unsigned k=0;k<400;k++)step25(g,0);
        for(unsigned j=0;j<9;j++){
            unsigned start=(d->row[j].forecast-1)*320u;
            for(unsigned k=0;k<960;k++)step25(g,k>=start && k<start+160u);
        }
        return;
    }
    if(mode==2){
        uint32_t s=mixed28(seed,0,0x18471e85u);
        for(unsigned i=0;i<5;i++){
            uint8_t set[]={0,1,2,3};
            shuffle28(set,4,&s);
            for(unsigned w=0;w<4;w++)d->row[4*i+w].weather=set[w];
        }
    }
    same_heat(g,400);
    for(unsigned j=0;j<d->n;j++){
        Entry28d *m=d->row+j;
        if(mode==1)m->weather=255;
        m->first=sensor28d(g);
        m->second=sensor28d(g);
        m->estimate=m->first==m->second?0:m->first>m->second?1:2;
        if(mode==2 && j==11){
            commit28d(d,sea);
            mfence();
            uint64_t latest=g->t0+(g->next+200u)*BLOCK_MS*TICKS_MS;
            uint64_t done=stamp();
            d->lead_us=done<latest?(uint32_t)((latest-done)/g_tsc_mhz):0;
            if(!d->lead_us)d->valid=0;
        }
        same_heat(g,200);
    }
}
