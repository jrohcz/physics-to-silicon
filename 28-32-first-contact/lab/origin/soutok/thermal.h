/* This file is specific to the lab's i5-3470T. No writes to thermal,
 * clock, voltage, fan or RAPL controls. Temperatures are DTS margins.
 * Each batch is finite, including one running without a cable. */
#define MAX_LOG 95000u
#define BLOCK_MS 25u
#define TICKS_MS (g_tsc_mhz*1000ull)
#define MIN_MARGIN 25u
typedef struct {
    uint32_t core,package,energy,rounds,late_us;
    uint16_t sum_core,sum_package;
    uint32_t abort_cause,activity;
} Sample;
_Static_assert(sizeof(Sample)==32,"log format");
typedef struct {
    Sample *log;
    uint32_t next, reason, rng;
    uint64_t energy0, hash, t0;
    uint32_t max_late, stop_tick;
} Gauge;
typedef struct { uint32_t a,b,c,d; } Reg;
static inline Reg cp(uint32_t n,uint32_t sub) {
    Reg v;
    __asm__ volatile ("cpuid" : "=a"(v.a),"=b"(v.b),"=c"(v.c),"=d"(v.d) : "a"(n),"c"(sub) : "memory");
    return v;
}
static inline uint64_t stamp(void) {
    __asm__ volatile ("lfence":::"memory");
    return rdtsc_fast();
}
/* Temporary in-RAM timer only. Wake from normal HLT at the next
 * observation instead of spending power polling the clock. */
static volatile uint32_t *lapic;
typedef struct __attribute__((packed)) {
    uint16_t lo,cs;
    uint8_t ist,type;
    uint16_t mid;
    uint32_t hi,zero;
} Entry;
static Entry vectors[256] __attribute__((aligned(64)));
static uint32_t naps[2];
__attribute__((naked,noinline))
static void bell(void) {
    __asm__ volatile("pushq %rax\n\tmovl $0xfee000b0,%eax\n\tmovl $0,(%rax)\n\tpopq %rax\n\tiretq");
}
__attribute__((naked,noinline))
static void stray(void){__asm__ volatile("iretq");}
static void interrupts(void) {
    for(unsigned i=32;i<256;i++){
        uint64_t addr=(uintptr_t)(i==255?stray:bell);
        vectors[i]=(Entry){(uint16_t)addr,8,0,0x8e,(uint16_t)(addr>>16),(uint32_t)(addr>>32),0};
    }
}
static inline void ring_at(uint64_t when){
    __asm__ volatile("wrmsr"::"c"(0x6e0u),"a"((uint32_t)when),"d"((uint32_t)(when>>32)):"memory");
}
static int enable_naps(void){
    if(!lapic || !(cp(1,0).c&(1u<<24)) || !(cp(6,0).a&4) ||
       !(cp(0x80000007,0).d&256))return 0;
    struct __attribute__((packed)) {uint16_t size; uint64_t base;} ptr={sizeof(vectors)-1,(uintptr_t)vectors};
    __asm__ volatile ("lidt %0"::"m"(ptr):"memory");
    lapic[0x80/4]=0;               /* task priority */
    lapic[0xf0/4]=0x1ffu;          /* enable, vector 255 spurious */
    if((lapic[0x350/4]&0x700u)==0x700u)
        lapic[0x350/4]|=0x10000u;  /* mask legacy ExtINT, leave NMIs alone */
    lapic[0x320/4]=0x400f1u;       /* deadline mode, vector 241 */
    mfence();
    ring_at(stamp()+TICKS_MS/5);
    uint64_t end=stamp()+2*TICKS_MS;
    while(stamp()<end && !(lapic[0x270/4]&(1u<<17)))__asm__ volatile("pause");
    if(!(lapic[0x270/4]&(1u<<17))){ring_at(0);return 0;}
    /* Confirm delivery of a pending alarm before ever halting. */
    __asm__ volatile("sti\n\tnop\n\tnop\n\tcli":::"memory");
    return !(lapic[0x270/4]&(1u<<17));
}
static inline void nap(uint64_t until) {
    ring_at(until);
    __asm__ volatile("sti\n\thlt\n\tcli":::"memory");
}
static inline void calm_until(uint64_t t) {
    if(stamp()+TICKS_MS/3<t && naps[cp(1,0).b>>25])
        nap(t-TICKS_MS/10);
    while(rdtsc_fast()<t) __asm__ volatile("pause");
}
static unsigned has_package;
static inline uint32_t core_sample(void){return (uint32_t)rdmsr(0x19cu);}
static inline uint32_t package_sample(void){return has_package?(uint32_t)rdmsr(0x1b1u):0u;}
static inline unsigned margin(uint32_t x){return (x>>16)&127u;}
static unsigned limit(uint32_t c,uint32_t p) {
    if(!(c>>31))return 1;
    if((c&0x15u) || (p&0x15u))return 2;
    if(margin(c)<MIN_MARGIN || (has_package && margin(p)<MIN_MARGIN))return 3;
    return 0;
}
static void reset_gauge(Gauge *g, uint64_t start, uint32_t random_state) {
    g->next=g->reason=g->max_late=g->stop_tick=0;
    g->rng=random_state;
    g->hash=0;
    g->t0=start;
    g->energy0=(uint32_t)rdmsr(0x611u);
}
/* All work windows stop doing work on any guard violation. Continue
 * observing the unchanged timeline so the reason stays in the record. */
static void step25(Gauge *g,int work) {
    if(g->next>=MAX_LOG){g->reason=5;return;}
    Sample row={0};
    uint64_t start=g->t0+g->next*BLOCK_MS*TICKS_MS;
    uint32_t n=0,s=g->rng;
    uint64_t h=g->hash;
    for(unsigned j=0;j<5;j++){
        uint64_t end=start+(j+1)*5*TICKS_MS;
        if(!g->reason){
            unsigned bad=limit(core_sample(),package_sample());
            if(bad){g->reason=bad;g->stop_tick=g->next;}
        }
        if(work && !g->reason) {
            while(rdtsc_fast()<end) {
                for(unsigned r=0;r<16;r++)h+=survey(&s);
                n+=16;
            }
        } else calm_until(end);
        uint64_t at=stamp();
        unsigned late=(unsigned)((at-end)/g_tsc_mhz);
        if(late>row.late_us)row.late_us=late;
        row.core=core_sample();
        row.package=package_sample();
        row.sum_core+=(uint16_t)margin(row.core);
        row.sum_package+=(uint16_t)margin(row.package);
        if(!g->reason){
            unsigned bad=limit(row.core,row.package);
            if(bad){g->reason=bad;g->stop_tick=g->next;}
        }
    }
    if(row.late_us>g->max_late)g->max_late=row.late_us;
    row.rounds=n;row.activity=(uint32_t)h;row.abort_cause=g->reason;
    row.energy=(uint32_t)(rdmsr(0x611u)-g->energy0);
    g->rng=s;g->hash=h;g->log[g->next++]=row;
}
#define MAX_SLOTS 1024u
typedef struct {
    uint32_t ticks, n;
    uint8_t active[MAX_SLOTS];
} Schedule;
typedef struct __attribute__((aligned(128))) {
    Gauge g;
    Schedule pilot;
    uint64_t start;
    uint32_t task;
} Island;
static Island here, abroad;
static void perform(Island *self, unsigned second);
static void pilot(Island *self) {
    Schedule *s=&self->pilot;
    for(unsigned i=0;i<s->n;i++)for(unsigned j=0;j<s->ticks;j++)
        step25(&self->g,s->active[i]!=0);
}
static uint32_t onboard, remote_id, remote_topology, remote_temp, remote_features;
static uint32_t sent __attribute__((aligned(128)));
static uint32_t returned __attribute__((aligned(128)));
static uint64_t remote_clock;
static unsigned launch_rc;
static int64_t offset_cycles;
static uint64_t sync_span;
static inline uint32_t acquire32(uint32_t *p){return __atomic_load_n(p,__ATOMIC_ACQUIRE);}
static inline void release32(uint32_t *p,uint32_t n){__atomic_store_n(p,n,__ATOMIC_RELEASE);}
/* Only a pre-run clock calibration and bookend barriers. While perform()
 * runs, neither island reads the other's work, readings or decisions. */
__attribute__((noinline,noreturn))
static void other_main(void) {
    naps[1]=enable_naps();
    remote_id=cp(1,0).b>>24;
    remote_topology=cp(11,0).d;
    remote_features=cp(6,0).a;
    remote_temp=core_sample();
    release32(&onboard,1);
    uint32_t seen=0;
    uint64_t attentive=stamp()+TICKS_MS*4;
    for(;;) {
        uint32_t k=acquire32(&sent);
        if(k==seen){
            if(naps[1] && stamp()>attentive)nap(stamp()+2*TICKS_MS);
            else __asm__ volatile("pause");
            continue;
        }
        seen=k;
        if(abroad.task==0)remote_clock=stamp();
        else perform(&abroad,1);
        attentive=stamp()+TICKS_MS;
        release32(&returned,k);
    }
}
static int wait_flag(uint32_t *p,uint32_t n,uint32_t ms) {
    uint64_t end=stamp()+ms*TICKS_MS;
    while(acquire32(p)!=n){if(stamp()>end)return 0;__asm__ volatile("pause");}
    return 1;
}
static int ipi(uint32_t id,uint32_t ctl) {
    for(unsigned i=0;i<2;i++){
        uint64_t end=stamp()+TICKS_MS*4;
        while(lapic[0x300u/4]&0x1000u)if(stamp()>end)return 0;
        if(!i){lapic[0x310u/4]=id<<24;lapic[0x300u/4]=ctl;}
    }
    return 1;
}
static int clock_pair(void){
    if(launch_rc || acquire32(&returned)!=acquire32(&sent))return 0;
    uint64_t best=~0ull;
    int64_t off=0;
    abroad.task=0;
    for(int i=0;i<16;i++){
        uint32_t k=acquire32(&sent)+1;
        uint64_t a=stamp();
        release32(&sent,k);
        if(!wait_flag(&returned,k,50))return 0;
        uint64_t b=stamp();
        if(b-a<best){
            best=b-a;
            off=(int64_t)remote_clock-(int64_t)(a+(b-a)/2);
        }
    }
    offset_cycles=off; sync_span=best;
    return best<TICKS_MS && off>-(int64_t)(TICKS_MS*5000) && off<(int64_t)(TICKS_MS*5000);
}
/* M92p only. Start the other physical core, never both SMT threads.
 * If topology differs, report it and leave the AP untouched. */
static unsigned wake_other(void) {
    if(cp(0,0).a<11 || (cp(1,0).a&0xffff0u)!=0x306a0u)return 1;
    if(!(cp(6,0).a&1) || !(cp(1,0).d&(1u<<9)))return 2;
    if((cp(1,0).b>>24)!=0 || cp(11,0).d!=0 || (cp(11,0).a&31u)!=1 ||
       (cp(11,0).b&0xffffu)!=2 || (cp(11,1).b&0xffffu)!=4)return 3;
    uint64_t apicbase=rdmsr(0x1b);
    if((apicbase&0xfffffd00ull)!=0xfee00900ull)return 4;
    lapic=(volatile uint32_t *)(uintptr_t)0xfee00000u;
    if((lapic[0x20u/4]>>24)!=0)return 5;
    memcpy((void *)(uintptr_t)0x50000u,second_boot,sizeof(second_boot));
    *(void (**)(void))(uintptr_t)0x51000u=other_main;
    mfence();
    if(!(lapic[0xf0/4]&0x100u))lapic[0xf0/4]=0x1ffu;
    if(!ipi(2,0xc500u))return 6;
    delay_ms(10);
    if(!ipi(2,0x4650u))return 7;
    delay_ms(1);
    if(!acquire32(&onboard) && !ipi(2,0x4650u))return 8;
    if(!wait_flag(&onboard,1,100))return 9;
    if(remote_id!=2 || remote_topology!=2 || !(remote_features&1))return 10;
    return 0;
}
