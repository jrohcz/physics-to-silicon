/* A trial is acknowledged first. No reception or servicing of requests
 * until it ends, even for long trials. Read an immutable result by id. */
static uint8_t extra[1280];
static uint32_t extra_n,pending,last_id,last_job,last_flags,dual;
static Census *ledger;
static uint32_t experiment32;
static Water coast;
static unsigned present;
static uint64_t elapsed;
static ProofD *repeated;
static uint32_t repeated_id;
static Rain32 *rain_atlas;
static Rails32 *rain_lines;
static uint32_t rain_id;
static RainExtra *rain_more;
static uint32_t rain_more_id;
#define MAGIC 0x28320001u
#define ERR 0xffff0000u
static void station_init(void){
    has_package=(cp(6,0).a>>6)&1u;
    here.g.log=arena_alloc(sizeof(Sample)*MAX_LOG,4096);
    abroad.g.log=arena_alloc(sizeof(Sample)*MAX_LOG,4096);
    ledger=arena_alloc(sizeof(Census),4096);
    memset(ledger,0,sizeof(Census));
    prepare28();
    evidence32=arena_alloc(sizeof(Past32),4096);
    colony=arena_alloc(sizeof(Bank),4096);
    if(inherited)cultivate(colony,inherited);
    scribe=arena_alloc(sizeof(Writer32),4096);
    catalogue=arena_alloc(sizeof(Volume32),4096);
    museum=arena_alloc(sizeof(PastE),4096);
    alphabet=arena_alloc(sizeof(AlphabetE),4096);
    school=arena_alloc(sizeof(ChronicleE),4096);
    stranger=arena_alloc(sizeof(OutsideE),4096);
    repeated=arena_alloc(sizeof(ProofD),4096);
    register_e=arena_alloc(sizeof(RegisterE),4096);
    pool_e=arena_alloc(sizeof(PoolE),4096);
    hall_f=arena_alloc(sizeof(HallF),4096);
    rain_atlas=arena_alloc(sizeof(Rain32),4096);
    rain_lines=arena_alloc(sizeof(Rails32),4096);
    rain_more=arena_alloc(sizeof(RainExtra),4096);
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
    if(self->task==6 && !second)meet28d(&self->g,inherited,public_salt,action28d);
    if(self->task==8){
        if(second)visitor_f(&self->g);else shore_f(&self->g);
    }
    if(self->task==7){
        if(second)outside_e(&self->g,public_salt,short_run);
        else lessons_e(school,alphabet,museum,inherited,short_run?16:counter_e,public_salt,
                       shore_day,note_e,&self->g);
    }
    if(self->task==3){
        if(second)visitor28(&self->g,public_salt,short_run);
        else society28(&continent,inherited,public_salt,short_run,shore_day,&self->g);
    }
    if(self->task==4){
        if(second)run_sky(&self->g,short_run);
        else ask28b(&village,inherited,public_salt,founder,short_run,shore_day,tomorrow,&self->g);
    }
    if(self->task==5){
        if(second)calendar_sky(&self->g,short_run);
        else watch28c(&diary,colony,inherited,policy28,public_salt,short_run,shore_day,seal28c,&self->g);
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
    if(current==8 && !last_flags){
        unsigned amount=samples_f(short_run);
        if(here.g.next!=amount || abroad.g.next!=amount ||
           !speaker_f.valid || !elder_f.valid)last_flags=512;
        dialogue_id=last_id;
    }
    if(current==7 && !last_flags){
        unsigned total=duration_e(short_run)*DAY_SAMPLES;
        if(here.g.next!=total || abroad.g.next!=total || !school->valid ||
           !stranger->valid || school->index!=stranger->index)last_flags=256;
        lesson_id=last_id;
        if(!short_run)counter_e++;
    }
    if(current==6 && !last_flags){
        if(!meeting.valid || here.g.next!=size28d(action28d))last_flags=128;
        meeting_id=last_id;
    }
    if(current==3 && !last_flags){
        unsigned total=half28(short_run)*2*DAY_SAMPLES;
        if(here.g.next!=total || abroad.g.next!=total || continent.detail!=45 || !sky.detail)
            last_flags=16;
        contact_id=last_id;
    }
    if(current==4 && !last_flags){
        unsigned total=count28b(short_run)*3*DAY_SAMPLES;
        if(here.g.next!=total || abroad.g.next!=total || !village.valid || !weather_report.valid)
            last_flags=32;
        modes_seen=last_id;
    }
    if(current==5 && !last_flags){
        unsigned total=length28c(short_run)*8*DAY_SAMPLES;
        if(here.g.next!=total || abroad.g.next!=total || !diary.valid || !climate_book.valid)
            last_flags=64;
        time_id=last_id;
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
    if(op==159){
        if(!id || id>=ERR || !inherited || b || a!=BUILD_ID ||
           len<3u || len>8u || card_stage==1)return ERR+150;
        Show32 measured;
        int n=show_rain32(&measured,rain_lines,inherited,p,len,check_heat);
        if(n<=0 || n>48)return ERR+151;
        return out_slice(&measured,(uint32_t)n*sizeof(Water),0);
    }
    if(op==157){
        if(!id || id>=ERR || !inherited || len || b || a!=BUILD_ID ||
           (rain_more_id && rain_more_id!=id) || card_stage==1)return ERR+140;
        if(!rain_more_id){
            int rc=rain_extra(rain_more,rain_lines,inherited,hardware_draw(),check_heat);
            if(rc)return ERR+140+(unsigned)rc;
            rain_more_id=id;
        }
        return sizeof(RainExtra);
    }
    if(op==158){
        if(!rain_more_id || id!=rain_more_id || a || len)return ERR+149;
        return out_slice(rain_more,sizeof(RainExtra),b);
    }
    if(op==155){
        if(!id || id>=ERR || !inherited || len || b || a!=BUILD_ID ||
           (rain_id && rain_id!=id) || card_stage==1)return ERR+130;
        if(!rain_id){
            int rc=rain32(rain_atlas,rain_lines,inherited,hardware_draw(),check_heat);
            if(rc)return ERR+130+(unsigned)rc;
            rain_id=id;
        }
        return sizeof(Rain32);
    }
    if(op==156){
        if(!rain_id || id!=rain_id || a || len)return ERR+139;
        return out_slice(rain_atlas,sizeof(Rain32),b);
    }
    if(op==151){
        if(!id || id>=ERR || !inherited || len || b || a!=BUILD_ID ||
           (register_id && register_id!=id) || card_stage==1)return ERR+112;
        if(!register_id){
            int rc=build_e(register_e,pool_e,inherited,hardware_draw(),check_heat);
            if(rc)return ERR+112+(unsigned)rc;
            register_id=id;
        }
        return sizeof(RegisterE);
    }
    if(op==152){
        if(!register_id || id!=register_id || a || len)return ERR+122;
        return out_slice(register_e,sizeof(RegisterE),b);
    }
    if(op==154){
        if(!dialogue_id || id!=dialogue_id || a>1 || len)return ERR+123;
        return a?out_slice(&elder_f,sizeof(ElderF),b):out_slice(&speaker_f,sizeof(SpeakerF),b);
    }
    if(op==149){
        if(!id || id>=ERR || a!=BUILD_ID || b || len || !volume_id || card_stage==1 ||
           catalogue->dictionary.best!=16)return ERR+100;
        if(repeated_id!=id){
            repeated_id=0;
            int rc=repeated_d(repeated,inherited,catalogue->dictionary.lo,catalogue->dictionary.hi,
                              hardware_draw(),check_heat);
            if(rc)return ERR+100+(unsigned)rc;
            repeated_id=id;
        }
        return sizeof(ProofD);
    }
    if(op==150){
        if(!repeated_id || id!=repeated_id || a || len)return ERR+109;
        return out_slice(repeated,sizeof(ProofD),b);
    }
    if(op==145){
        if(!volume_id || !id || id>=ERR || a!=BUILD_ID || b || len ||
           catalogue->dictionary.best!=16 || (seal_id && id!=seal_id))return ERR+89;
        if(!seal_id){
            int rc=prepare_e(museum,inherited);
            if(rc)return ERR+90+(unsigned)rc;
            alphabet_e(alphabet,&catalogue->dictionary);
            seal_id=id;
        }
        return sizeof(PastE);
    }
    if(op==146){
        if(!seal_id || id!=seal_id || a>1 || len)return ERR+94;
        return a?out_slice(alphabet,sizeof(AlphabetE),b):out_slice(museum,sizeof(PastE),b);
    }
    if(op==148){
        if(!lesson_id || id!=lesson_id || a>1 || len)return ERR+95;
        return a?out_slice(stranger,sizeof(OutsideE),b):out_slice(school,sizeof(ChronicleE),b);
    }
    if(op==139){
        if(!id || id>=ERR || a!=BUILD_ID || b || len || !inherited || card_stage==1)return ERR+70;
        if(volume_id!=id){
            volume_id=0;
            int rc=read32c(scribe,catalogue,inherited,check_heat);
            if(rc)return ERR+72+(unsigned)rc;
            volume_id=id;
        }
        return sizeof(Volume32);
    }
    if(op==140){
        if(!volume_id || volume_id!=id || a || len)return ERR+78;
        return out_slice(catalogue,sizeof(Volume32),b);
    }
    if(op==141){
        if(!volume_id || !id || id>=ERR || a!=BUILD_ID || b || len ||
           catalogue->dictionary.best!=16)return ERR+79;
        if(card_stage==1 && card_id==id)return id;
        if(card_id==id || card_stage==1)return ERR+80;
        int rc=deal32c();
        if(rc)return ERR+80+(unsigned)rc;
        card_id=id;card_stage=1;
        return id;
    }
    if(op==142){
        if(!id || card_id!=id || len || b || a>=(1u<<catalogue->dictionary.width))return ERR+85;
        if(card_stage==2 && a==record32c.word)return !!(water32c.now&BAY32);
        if(card_stage!=1 || check_heat())return ERR+86;
        uint32_t answer=answer32c(a);
        card_stage=2;
        return answer;
    }
    if(op==143){
        if(!id || card_id!=id || card_stage!=2 || a || b || len)return ERR+87;
        return out_slice(&record32c,sizeof(record32c),0);
    }
    if(op==144){
        if(len || a || b)return ERR+88;
        uint32_t numbers[]={volume_id,card_id,card_stage};
        memcpy(extra,numbers,sizeof(numbers));extra_n=sizeof(numbers);
        return BUILD_ID;
    }
    if(op==138){
        if(!meeting_id || id!=meeting_id || a)return ERR+24;
        return out_slice(&meeting,sizeof(meeting),b);
    }
    if(op==136){
        if(!time_id || id!=time_id || a>1)return ERR+22;
        unsigned n=length28c(short_run)*4;
        return a?out_slice(&climate_book,24+n*sizeof(SkyTrial),b):
                 out_slice(&diary,624+n*sizeof(TwoDays),b);
    }
    if(op==131){
        if(!id || a!=BUILD_ID || len || !inherited)return ERR+18;
        proof_id=0;
        int rc=trace32(evidence32,inherited,check_heat);
        if(rc)return ERR+32+(unsigned)rc;
        proof_id=id;
        return sizeof(Past32);
    }
    if(op==132){
        if(!proof_id || id!=proof_id || a)return ERR+19;
        return out_slice(evidence32,sizeof(Past32),b);
    }
    if(op==134){
        if(!modes_seen || id!=modes_seen || a>1)return ERR+20;
        unsigned n=count28b(short_run);
        return a?out_slice(&weather_report,16+n*sizeof(SkyTrial),b):
                 out_slice(&village,24+n*sizeof(Trial28),b);
    }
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
        public_salt=a;short_run=b;dual=1;pending=3;contact_id=0;modes_seen=0;time_id=0;
    } else if(op==133 && b<256 && !len && inherited && !launch_rc && naps[0] && naps[1]){
        if(!legal(inherited,b&127u))return ERR+21;
        public_salt=a;short_run=b>>7;founder=b&127u;dual=1;pending=4;modes_seen=0;contact_id=0;time_id=0;
    } else if(op==135 && b<0x02000000u && !len && inherited && !launch_rc && naps[0] && naps[1]){
        if(!legal(inherited,b&255u) || !legal(inherited,(b>>8)&255u) ||
           !legal(inherited,(b>>16)&255u) || colony->n!=354)return ERR+23;
        public_salt=a;short_run=b>>24;policy28=b&0xffffffu;
        dual=1;pending=5;modes_seen=0;contact_id=0;time_id=0;
    } else if(op==137 && b>=1 && b<=3 && !len && inherited && !launch_rc && naps[0] && naps[1]){
        public_salt=a;action28d=b;dual=0;pending=6;meeting_id=0;
    } else if(op==153 && a==BUILD_ID && b<2 && !len && register_id && register_e->meanings<=MAX_F &&
              (b || count_f<8) && !launch_rc && naps[0] && naps[1]){
        short_run=b;dual=1;pending=8;dialogue_id=0;
        modes_seen=0;contact_id=0;time_id=0;
    } else if(op==147 && b<2 && !len && seal_id && counter_e<16 && !launch_rc && naps[0] && naps[1]){
        public_salt=a;short_run=b;dual=1;pending=7;lesson_id=0;
        modes_seen=0;contact_id=0;time_id=0;
    } else return ERR+9;
    last_job=pending;last_id=id;
    return id;
}
