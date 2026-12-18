/* A trial is acknowledged first. No reception or servicing of requests
 * until it ends, even for long trials. Read an immutable result by id. */
static uint8_t extra[1280];
static uint32_t extra_n,pending,last_id,last_job,last_flags,dual;
static Census *ledger;
static uint32_t experiment32;
static Water coast;
static unsigned present;
static uint64_t elapsed;
#define MAGIC 0x28320001u
#define ERR 0xffff0000u
static void station_init(void){
    has_package=(cp(6,0).a>>6)&1u;
    here.g.log=arena_alloc(sizeof(Sample)*MAX_LOG,4096);
    abroad.g.log=arena_alloc(sizeof(Sample)*MAX_LOG,4096);
    ledger=arena_alloc(sizeof(Census),4096);
    memset(ledger,0,sizeof(Census));
    prepare28();
    interrupts();
    launch_rc=wake_other();
    naps[0]=enable_naps();
    if(!launch_rc && !clock_pair())launch_rc=11;
}
static uint32_t status(void) {
    uint32_t v[]={
      MAGIC,BUILD_ID,cp(1,0).a,cp(6,0).a,cp(1,0).b>>24,cp(11,0).a,cp(11,0).b,cp(11,1).b,
      (uint32_t)rdmsr(0x1b), (uint32_t)g_tsc_mhz,g_rapl_esu, (cp(6,0).a&1)?core_sample():0,package_sample(),
      launch_rc,acquire32(&onboard),remote_id,remote_topology,remote_temp,remote_features,
      (uint32_t)offset_cycles,(uint32_t)((uint64_t)offset_cycles>>32),(uint32_t)sync_span,
      last_id,last_job,last_flags,dual,here.g.next,dual?abroad.g.next:0,
      here.g.reason,dual?abroad.g.reason:0,here.g.max_late,dual?abroad.g.max_late:0,
      (uint32_t)elapsed,(uint32_t)(elapsed>>32),acquire32(&sent),acquire32(&returned),MIN_MARGIN,
      naps[0],naps[1]
    };
    extra_n=sizeof(v);memcpy(extra,v,sizeof(v));return MAGIC;
}
static void perform(Island *self, unsigned second) {
    reset_gauge(&self->g,self->start,0x3371b93u+second);
    calm_until(self->start);
    if(self->task==1)pilot(self);
    if(self->task==3){
        if(second)visitor28(&self->g,public_salt,short_run);
        else society28(&continent,inherited,public_salt,short_run,shore_day,&self->g);
    }
}
/* Fixed size proposals per 5 ms, not an unrestricted busy loop. This
 * diagnostic log is per batch, different from the 25 ms thermal logs. */
static void evolve(void) {
    Gauge *g=&here.g;
    memset(ledger,0,sizeof(Census));
    present=0;
    experiment32=0;
    reset_gauge(g,stamp()+10*TICKS_MS,0);
    calm_until(g->t0);
    for(unsigned family=0;family<FAMILIES;family++){
        for(unsigned mode=0;mode<3;mode++){
            Search32 s;
            birth32(&s,ledger,family,mode);
            uint8_t *diary=diary32(ledger,mode);
            for(unsigned k=0;k<STEPS32/128;k++){
                Sample row={0};
                uint64_t end=g->t0+(g->next+1)*5*TICKS_MS;
                g->reason=limit(core_sample(),package_sample());
                if(!g->reason){
                    for(unsigned j=0;j<128;j++)try32(&s,diary);
                    row.rounds=128;
                    row.activity=s.score;
                }
                row.core=core_sample();
                row.package=package_sample();
                row.sum_core=(uint16_t)margin(row.core);
                row.sum_package=(uint16_t)margin(row.package);
                if(!g->reason)g->reason=limit(row.core,row.package);
                row.abort_cause=g->reason;
                if(stamp()>end)row.late_us=(uint32_t)((stamp()-end)/g_tsc_mhz);
                if(row.late_us>g->max_late)g->max_late=row.late_us;
                row.energy=(uint32_t)(rdmsr(0x611)-g->energy0);
                g->log[g->next++]=row;
                if(g->reason)return;
                if(row.late_us>10000){last_flags=8;return;}
                calm_until(end);
            }
            keep32(ledger,family,mode);
        }
    }
    experiment32=last_id;
}
_Static_assert(3*FAMILIES*(STEPS32/128)<=MAX_LOG,"search record space");
static void run_pending(void) {
    unsigned current=pending;
    pending=0;last_flags=0;
    uint64_t t=stamp();
    if(current==2){evolve();elapsed=stamp()-t;return;}
    if(dual && !clock_pair()){last_flags=1;dual=0;here.g.next=0;return;}
    here.task=current;
    here.start=stamp()+100*TICKS_MS;
    uint32_t k=0;
    if(dual) {
        abroad.start=here.start+offset_cycles;
        abroad.task=current;
        k=acquire32(&sent)+1;
        release32(&sent,k);
    }
    perform(&here,0);
    if(dual && !wait_flag(&returned,k,2000)){
        last_flags|=2;dual=0;launch_rc=12;
    }
    elapsed=stamp()-t;
    if(current==3 && !last_flags){
        unsigned total=half28(short_run)*2*DAY_SAMPLES;
        if(here.g.next!=total || abroad.g.next!=total || continent.detail!=45 || !sky.detail)
            last_flags=16;
        contact_id=last_id;
    }
}
static uint32_t out_slice(const void *p,uint32_t len,uint32_t i){
    if(i>=len)return ERR+8;
    extra_n=len-i;
    if(extra_n>sizeof(extra))extra_n=sizeof(extra);
    memcpy(extra,(const uint8_t *)p+i,extra_n);
    return extra_n;
}
static uint32_t command(uint32_t op,uint32_t id,uint32_t a,uint32_t b,const uint8_t *p,uint32_t len){
    if(op==120)return status();
    if(op==129){
        if(!contact_id || id!=contact_id || a>1)return ERR+17;
        return out_slice(a?&sky:&continent,16+2*half28(short_run)*sizeof(Day),b);
    }
    if(op==130){
        memcpy(extra,&inherited,8);extra_n=8;return BUILD_ID;
    }
    if(op==121){
        if(!id || id!=last_id)return ERR+1;
        if(a>dual)return ERR+2;
        Gauge *g=a?&abroad.g:&here.g;
        return out_slice(g->log,g->next*sizeof(Sample),b);
    }
    if(op>=124 && op<=127){
        if(!experiment32 || id!=experiment32)return ERR+10;
        if(op==124)return out_slice(ledger,sizeof(Census),b);
        if(!ledger->sea)return ERR+11;
        if(op==125){
            if(a>3 || len)return ERR+12;
            coast=initial32(ledger->sea,a);
            present=1;
            memcpy(extra,&coast,sizeof(coast));extra_n=sizeof(coast);
            return 10;
        }
        if(!present)return ERR+13;
        if(op==126){
            if(!legal(ledger->sea,a) || len)return ERR+14;
            Water outcome=after(coast,ledger->sea,pair32(a));
            memcpy(extra,&outcome,sizeof(outcome));extra_n=sizeof(outcome);
            return (outcome.now&BAY32)!=0;
        }
        if(len!=sizeof(coast))return ERR+15;
        Water w;
        memcpy(&w,p,sizeof(w));
        if(((w.now|w.ebb|w.dry)&~ledger->sea) || (w.now&w.ebb) ||
           (w.now&w.dry) || (w.ebb&w.dry))return ERR+16;
        coast=w;
        memcpy(extra,&coast,sizeof(coast));extra_n=sizeof(coast);
        return 10;
    }
    if(!id || id>=ERR)return ERR+3;
    if(last_id==id)return id;
    if(!(cp(6,0).a&1) || limit(core_sample(),package_sample()))return ERR+4;
    if(op==122){
        if(!a || a>400 || len==0 || len>MAX_SLOTS || len*a>MAX_LOG || b>1)return ERR+5;
        if(b && launch_rc)return ERR+6;
        for(unsigned j=0;j<len;j++){
            if(p[j]>b+1u || p[j]==3u)return ERR+7;
            here.pilot.active[j]=p[j]&1u;
            abroad.pilot.active[j]=(p[j]>>1)&1u;
        }
        here.pilot.n=abroad.pilot.n=len;
        here.pilot.ticks=abroad.pilot.ticks=a;
        dual=b;pending=1;
    } else if(op==123 && a==BUILD_ID && !b && !len && !experiment32 && naps[0]){
        dual=0;pending=2;
    } else if(op==128 && b<=1 && !len && inherited && !launch_rc && naps[0] && naps[1]){
        public_salt=a;short_run=b;dual=1;pending=3;contact_id=0;
    } else return ERR+9;
    last_job=pending;last_id=id;
    return id;
}
