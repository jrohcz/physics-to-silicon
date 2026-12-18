/* 28B. Two daily actions and a third-day forecast. Forecasting is done
 * with the same physical move as E32. Nothing on this side is told
 * whether the environment is reacting, nor the sign of future weather. */
#define QUESTIONS 632u
#define CANDIDATES 45u
typedef struct {
    uint64_t forecasts;
    uint32_t lead_us;
    int16_t climate[3];
    uint8_t wind,second,role,act0,act1,pad;
} Trial28;
typedef struct {
    uint32_t n,founder,winner,reader,score,valid;
    Trial28 rows[QUESTIONS];
} Village;
_Static_assert(sizeof(Trial28)==24,"forecast log");
_Static_assert(sizeof(Village)==15192,"forecast report");
typedef int32_t (*Action28)(void *,unsigned,unsigned);
typedef int32_t (*Future28)(void *,unsigned,Trial28 *);
static unsigned count28b(unsigned pilot_run){return pilot_run?32u:QUESTIONS;}
static void ask28b(Village *town,uint64_t sea,uint32_t seed,unsigned base,unsigned pilot_run,
                   Action28 attempt,Future28 weather,void *clock){
    uint8_t actions[CANDIDATES+83],survivors[CANDIDATES],view[CANDIDATES];
    unsigned n=choices28(sea,actions);
    town->n=count28b(pilot_run);
    town->founder=base;
    town->valid=0;
    if(n!=CANDIDATES || !legal(sea,base))return;
    uint16_t food[CANDIDATES][CANDIDATES];
    unsigned scores[128]={0};
    for(unsigned i=0;i<n;i++){
        survivors[i]=(uint8_t)i;
        for(unsigned j=0;j<n;j++)food[i][j]=0;
    }
    uint32_t mutation=mixed28(seed,0,0x68f13f93u);
    uint32_t rain=mixed28(seed,1,0x16b95a03u);
    shuffle28(survivors,n,&mutation);
    unsigned counter=0;
    const unsigned kept[]={45,6,2}, exposures[]={1,2,3};
    /* No statement of the preferred second response. Rank competing
     * choices only by the predictions they allowed their readers to make. */
    unsigned stages=pilot_run?1:3;
    unsigned holdout=pilot_run?2:16;
    uint8_t order[16];
    for(unsigned i=0;i<holdout;i++)order[i]=(uint8_t)(i%2);
    shuffle28(order,holdout,&mutation);
    for(unsigned level=0;level<=stages;level++){
        unsigned frozen=level==stages;
        unsigned active=frozen?holdout:pilot_run?2:kept[level];
        unsigned times=frozen?1:exposures[level];
        if(!frozen)shuffle28(survivors,active,&mutation);
        for(unsigned m=0;m<active;m++){
            unsigned who=frozen?survivors[0]:survivors[m];
            unsigned repeat=frozen?order[m]:0;
            unsigned question=repeat?base:actions[who];
            for(unsigned group=0;group<times;group++){
                uint8_t winds[8]={0,1,2,3,0,1,2,3};
                shuffle28(winds,8,&rain);
                for(unsigned j=0;j<8;j++){
                    if(counter>=town->n)return;
                    Trial28 *q=&town->rows[counter];
                    q->wind=winds[j];q->second=(uint8_t)question;q->pad=0;
                    q->role=(uint8_t)(frozen?(3+repeat):level);
                    Water stimulus=initial32(sea,q->wind);
                    q->act0=(uint8_t)landed(stimulus,sea,base);
                    q->act1=(uint8_t)landed(stimulus,sea,question);
                    q->climate[0]=(int16_t)attempt(clock,counter*3,q->act0);
                    q->climate[1]=(int16_t)attempt(clock,counter*3+1,q->act1);
                    Water observations=arrive(sea,q->climate[0]>0?EAST32:WEST32,
                                                 q->climate[1]>0?EAST32:WEST32);
                    uint64_t votes=0;
                    for(unsigned k=0;k<n;k++)
                        votes|=(uint64_t)landed(observations,sea,actions[k])<<k;
                    q->forecasts=votes;
                    __asm__ volatile("":::"memory");
                    /* Predictions are fixed BEFORE the environment arrives. */
                    q->climate[2]=(int16_t)weather(clock,counter,q);
                    if(!frozen){
                        for(unsigned k=0;k<n;k++){
                            if(((votes>>k)&1u)==(unsigned)(q->climate[2]>0))food[who][k]++;
                            if(food[who][k]>scores[who])scores[who]=food[who][k];
                        }
                    }
                    counter++;
                }
            }
        }
        if(!frozen){
            rank28(survivors,active,scores,&mutation);
            if(level+1==stages){
                unsigned champion=survivors[0];
                for(unsigned k=0;k<n;k++)view[k]=(uint8_t)k;
                shuffle28(view,n,&mutation);
                for(unsigned k=0;k<n;k++)if(food[champion][view[k]]==scores[champion]){
                    town->winner=actions[champion];
                    town->reader=actions[view[k]];
                    town->score=scores[champion];
                    break;
                }
            }
        }
    }
    town->valid=counter==town->n;
}
