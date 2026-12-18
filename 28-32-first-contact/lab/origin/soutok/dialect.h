/* E28F. A learned pair of rhythms. Each present question also becomes
 * a part of tomorrow's past. Only the wet trajectory survives in play. */
#define MAX_F 640u
#define TRAIN_F 66u
#define FUTURE_F 96u
typedef struct {
    uint8_t which[MAX_F*MAX_F],score[MAX_F*MAX_F];
    uint16_t keys[MAX_F];
    unsigned n,best,left,right,ties;
} HallF;
typedef struct {int16_t question,example;uint32_t pad;Water water;} LessonF;
typedef struct {int16_t question;uint8_t answer,pad;uint32_t lead;Water water;} TurnF;
typedef struct {
    uint32_t train,n,rhythms,first,second,score,ties,lead,valid,pad;
    LessonF lesson[TRAIN_F];
    TurnF reply[FUTURE_F];
} SpeakerF;
typedef struct {
    uint32_t train,n,law,index,valid,pad;
    uint8_t question[TRAIN_F+FUTURE_F],answer[TRAIN_F+FUTURE_F];
    int16_t heard[FUTURE_F];
    uint32_t end;
} ElderF;
_Static_assert(sizeof(SpeakerF)==5224 && sizeof(ElderF)==544,"dialogue");
static inline unsigned teach_f(unsigned short_test){return short_test?10:TRAIN_F;}
static inline unsigned talk_f(unsigned short_test){return short_test?8:FUTURE_F;}
static inline unsigned samples_f(unsigned trial){return 96*teach_f(trial)+48*talk_f(trial);}
static unsigned open_f(HallF *h,const RegisterE *r){
    h->n=0;
    for(unsigned key=0;key<4096;key++)if(r->both[key]){
        if(h->n==MAX_F)return 0;
        h->keys[h->n++]=(uint16_t)key;
    }
    return h->n;
}
/* Train on the finite transition relation observed during the full 32E
 * experiment. No assumptions about which pairs are shift registers. */
static void selection_f(HallF *h,unsigned round,unsigned part,unsigned last,unsigned q,unsigned teacher){
    unsigned n=h->n;
    if(!part)h->best=h->left=h->right=h->ties=0;
    for(unsigned i=part*n/20;i<(part+1)*n/20;i++){
        for(unsigned j=0;j<n;j++){
            unsigned k=i*n+j;
            unsigned key=h->keys[q?j:i];
            unsigned x=round?h->which[k]:0;
            unsigned observed=(key>>(3u-x))&1u;
            unsigned score=round>1?h->score[k]+(observed==teacher):0;
            h->which[k]=(uint8_t)change_e(key>>4,x);
            h->score[k]=(uint8_t)score;
            if(last){
                if(score>h->best || !h->ties){
                    h->left=h->keys[i];h->right=h->keys[j];
                    h->best=score;h->ties=1;
                }else if(score==h->best)h->ties++;
            }
        }
    }
}
/* Frozen player. The only history argument is Water. This never sees
 * a truth table, the log of measurements or any previous message. */
typedef struct {uint32_t rhythm[2];} PairF;
__attribute__((noinline))
static unsigned respond_f(Water *w,uint64_t sea,const PairF *f,int signal){
    return rhythm32e(w,sea,f->rhythm[signal>0]);
}
static PairF freeze_f(HallF *h,const RegisterE *r,SpeakerF *s,Water *w,uint64_t sea){
    s->first=h->left;s->second=h->right;
    s->score=h->best;s->ties=h->ties;
    PairF f={{r->both[h->left],r->both[h->right]}};
    *w=past54(sea,0);
    enter_e(w,sea);
    for(unsigned i=0;i<s->train;i++){
        respond_f(w,sea,&f,s->lesson[i].question);
        s->lesson[i].water=*w;
    }
    return f;
}
typedef struct {
    void *user;
    int32_t (*listen)(void *);
    void (*idle)(void *);
    uint32_t (*remaining)(void *,unsigned);
    void (*speak)(void *,unsigned);
} ReceiverF;
static void speak_f(ReceiverF *c,unsigned short_test,uint64_t sea,HallF *h,
                    const RegisterE *r,SpeakerF *s){
    memset(s,0,sizeof(*s));
    s->train=teach_f(short_test);s->n=talk_f(short_test);
    s->rhythms=open_f(h,r);
    if(!s->rhythms)return;
    Water w={0};PairF f={{0,0}};
    for(unsigned i=0;i<s->train;i++){
        LessonF *d=&s->lesson[i];
        d->question=(int16_t)c->listen(c->user);
        for(unsigned j=0;j<24;j++)c->idle(c->user);
        d->example=(int16_t)c->listen(c->user);
        unsigned final=i+1==s->train;
        for(unsigned j=0;j<24;j++){
            if(j<20)selection_f(h,i,j,final,d->question>0,d->example>0);
            if(j==20 && final){
                f=freeze_f(h,r,s,&w,sea);
                __asm__ volatile("":::"memory");
                s->lead=c->remaining(c->user,4);
            }
            c->idle(c->user);
        }
    }
    for(unsigned i=0;i<s->n;i++){
        int32_t heat=c->listen(c->user);
        unsigned answer=respond_f(&w,sea,&f,heat);
        TurnF *d=&s->reply[i];
        d->answer=(uint8_t)answer;d->question=(int16_t)heat;d->water=w;
        __asm__ volatile("":::"memory");
        d->lead=c->remaining(c->user,3);
        c->speak(c->user,answer);
    }
    s->valid=!!s->lead;
}
