/* A trial is acknowledged first. No reception or servicing of requests
 * until it ends, even for long trials. Read an immutable result by id. */
static uint8_t extra[1280];
static uint32_t extra_n,pending,last_id,last_job,last_flags,dual;
static uint64_t elapsed;
#define MAGIC 0x28320001u
#define ERR 0xffff0000u
static void station_init(void){
    has_package=(cp(6,0).a>>6)&1u;
    here.g.log=arena_alloc(sizeof(Sample)*MAX_LOG,4096);
    abroad.g.log=arena_alloc(sizeof(Sample)*MAX_LOG,4096);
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
}
static void run_pending(void) {
    unsigned current=pending;
    pending=0;last_flags=0;
    uint64_t t=stamp();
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
    if(op==121){
        if(!id || id!=last_id)return ERR+1;
        if(a>dual)return ERR+2;
        Gauge *g=a?&abroad.g:&here.g;
        return out_slice(g->log,g->next*sizeof(Sample),b);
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
    } else return ERR+9;
    last_job=pending;last_id=id;
    return id;
}
