/* 28. A contestant inherits the choice of one legal step. It cannot
 * see the visitor's preference. This file is also run on recorded
 * thermometer observations by the offline verifier. */
#define MAX_DAYS 904u
#define DAY_SAMPLES 48u
typedef struct {
    uint8_t weather,edge,role,early;
    int32_t delta;
} Day;
typedef struct {
    uint32_t half,one,two,detail;
    Day day[MAX_DAYS];
} Account;
_Static_assert(sizeof(Account)==7248,"accounts");
static uint32_t mixed28(uint32_t public_seed,unsigned part,unsigned salt){
    uint32_t x=public_seed^(part?0xa6097a31u:0xbb71e5d7u)^salt;
    return x?x:0x9b3c1517u;
}
static void shuffle28(uint8_t *a,unsigned n,uint32_t *s){
    for(unsigned j=n;j>1;j--){
        unsigned k=draw(s)%j;
        uint8_t v=a[k];a[k]=a[j-1];a[j-1]=v;
    }
}
static unsigned training28(unsigned pilot_run){return pilot_run?32:388;}
static unsigned half28(unsigned pilot_run){return pilot_run?40:452;}
/* The public winds are common initial conditions. All other state
 * used by the two participants is private to the respective routine. */
static void winds28(uint8_t *dest,uint32_t seed,unsigned part,unsigned pilot_run){
    uint32_t s=mixed28(seed,part,0x126afa90u);
    unsigned n=0;
    for(unsigned k=0;k<half28(pilot_run);){
        uint8_t group[]={0,1,2,3};
        unsigned n_per=k<training28(pilot_run)?1:2;
        shuffle28(group,4,&s);
        for(unsigned j=0;j<4;j++)for(unsigned r=0;r<n_per;r++)dest[n++]=group[j];
        k+=4*n_per;
    }
}
/* Available actions are obtained solely by looking at wet/stone borders. */
static unsigned choices28(uint64_t sea,uint8_t *a){
    unsigned n=0;
    for(unsigned e=0;e<128;e++)if(legal(sea,e))a[n++]=(uint8_t)e;
    return n;
}
static void rank28(uint8_t *p,unsigned n,const unsigned *food,uint32_t *s){
    shuffle28(p,n,s);
    for(unsigned i=1;i<n;i++){
        uint8_t v=p[i];
        unsigned j=i;
        while(j && food[p[j-1]]<food[v]){
            p[j]=p[j-1];j--;
        }
        p[j]=v;
    }
}
/* No receive argument other than the locally observed climate. */
typedef int32_t (*Experience)(void *,unsigned,unsigned);
static unsigned do_day(Account *a,unsigned day,uint64_t sea,unsigned wind,unsigned e,
                        unsigned role,Experience local,void *clock){
    Water w=initial32(sea,wind);
    unsigned early=landed(w,sea,e);
    int32_t delta=local(clock,day,early);
    a->day[day]=(Day){(uint8_t)wind,(uint8_t)e,(uint8_t)role,(uint8_t)early,delta};
    return delta>0;
}
static void society28(Account *a,uint64_t sea,uint32_t seed,unsigned pilot_run,
                      Experience local,void *clock) {
    const unsigned size[5]={45,16,8,4,2};
    const unsigned laps[5]={1,1,2,3,4};
    a->half=half28(pilot_run);
    unsigned day=0;
    for(unsigned part=0;part<2;part++){
        uint8_t wind[452],team[128];
        unsigned food[128]={0};
        unsigned n=choices28(sea,team);
        a->detail=n;
        if(n!=45){a->detail=0;return;}
        uint32_t s=mixed28(seed,part,0x174c7be3u);
        shuffle28(team,n,&s);
        winds28(wind,seed,part,pilot_run);
        unsigned pos=0;
        for(unsigned stage=0;stage<(pilot_run?1:5);stage++){
            n=pilot_run?8:size[stage];
            for(unsigned tour=0;tour<laps[stage];tour++){
                shuffle28(team,n,&s);
                for(unsigned j=0;j<n;j++){
                    unsigned e=team[j];
                    for(unsigned h=0;h<4;h++){
                        food[e]+=do_day(a,day,sea,wind[pos],e,stage,local,clock);
                        pos++;day++;
                    }
                }
            }
            rank28(team,n,food,&s);
        }
        unsigned winner=team[0];
        if(part==0)a->one=winner;
        else a->two=winner;
        if(pos!=training28(pilot_run)){a->detail=0;return;}
        /* Frozen, matched interventions by the experimenter. No further
         * selection. Use an opposing physical action for this weather,
         * never negate a response in the path that drives real work. */
        while(pos<a->half){
            unsigned w=wind[pos];
            unsigned flip=draw(&s)&1u;
            Water snapshot=initial32(sea,w);
            unsigned counter[128],count=0;
            unsigned answer=landed(snapshot,sea,winner);
            for(unsigned e=0;e<128;e++){
                if(legal(sea,e) && landed(snapshot,sea,e)!=answer)counter[count++]=e;
            }
            if(!count || w!=wind[pos+1]){a->detail=0;return;}
            unsigned other=counter[draw(&s)%count];
            for(unsigned j=0;j<2;j++){
                unsigned oppose=flip^j;
                do_day(a,day,sea,w,oppose?other:winner,5+oppose,local,clock);
                day++;pos++;
            }
        }
    }
}
