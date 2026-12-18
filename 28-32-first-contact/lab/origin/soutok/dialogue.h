/* Physical transport for E28F. Calendar only. No cross-reading of the
 * arrays while a session is active. The visitor draws its test input at
 * the start of each turn, after selection has already ended. */
static RegisterE *register_e;
static PoolE *pool_e;
static HallF *hall_f;
static uint32_t register_id,dialogue_id,count_f;
static SpeakerF speaker_f __attribute__((aligned(4096)));
static ElderF elder_f __attribute__((aligned(4096)));
static uint8_t convention_f[8];
static int32_t local_f(void *g){return climate((Gauge *)g);}
static void still_f(void *g){step25((Gauge *)g,0);}
static void answer_f(void *g,unsigned bit){gesture((Gauge *)g,bit);}
static unsigned left_f(void *clock,unsigned steps){
    Gauge *g=clock;
    mfence();
    uint64_t now=stamp(),deadline=g->t0+(g->next+steps)*BLOCK_MS*TICKS_MS;
    return now>=deadline?0:(uint32_t)((deadline-now)/g_tsc_mhz);
}
static void shore_f(Gauge *g){
    ReceiverF source={g,local_f,still_f,left_f,answer_f};
    speak_f(&source,short_run,inherited,hall_f,register_e,&speaker_f);
}
static void visitor_f(Gauge *g){
    ElderF *v=&elder_f;
    memset(v,0,sizeof(*v));
    v->train=teach_f(short_run);v->n=talk_f(short_run);
    uint32_t lottery=hardware_draw();
    if(!lottery)return;
    v->index=0xffffffffu;
    if(short_run)v->law=lottery&7u;
    else{
        if(!count_f){
            for(unsigned i=0;i<8;i++)convention_f[i]=(uint8_t)i;
            shuffle28(convention_f,8,&lottery);
        }
        if(count_f>=8)return;
        v->index=count_f;
        v->law=convention_f[count_f++];
    }
    unsigned failed=0;
    for(unsigned i=0;i<v->train+v->n;i++){
        unsigned draw_f=hardware_draw();
        if(draw_f<2)failed=1;
        unsigned q=draw_f&1u;
        v->question[i]=(uint8_t)q;
        unsigned a=0;
        if(i>=2){
            unsigned newer=(v->law&1u)^q;
            a=v->question[i-2+newer]^((v->law>>(1u+q))&1u);
        }
        v->answer[i]=(uint8_t)a;
        gesture(g,q);
        if(i<v->train){
            rest_half_day(g);
            gesture(g,a);
            rest_half_day(g);
        }else v->heard[i-v->train]=(int16_t)climate(g);
    }
    v->valid=!failed;
}
