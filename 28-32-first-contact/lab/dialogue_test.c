/* Replay the exact speaker from local sensor samples, never reading
 * any signal from the external participant or its hidden convention. */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "wave.h"
#include "land.h"
#include "recur.h"
#include "late.h"
#include "origin/soutok/register.h"
#include "origin/soutok/dialect.h"
static RegisterE r;
static SpeakerF s;
static HallF council;
typedef struct {unsigned slot,trial,read,called,spoken;} MockF;
static int32_t receive(void *user){
    MockF *q=user;
    int16_t heat;
    if(fread(&heat,2,1,stdin)!=1)exit(21);
    q->read++;
    q->slot+=24;
    return heat;
}
static void pause_one(void *user){((MockF *)user)->slot++;}
static uint32_t allowance(void *user,unsigned n){
    MockF *q=user;
    unsigned first=96*teach_f(q->trial);
    if(!q->called){
        if(n!=4 || q->slot+n!=first || q->read!=2*s.train)exit(22);
    }else if(n!=3 || q->slot!=first+q->spoken*48+24)exit(23);
    q->called++;
    return n*25000;
}
static void send_out(void *user,unsigned bit){
    MockF *q=user;
    if(bit!=s.reply[q->spoken].answer)exit(24);
    q->spoken++;
    q->slot+=24;
}
int main(int argc,char **argv){
    if(argc!=2)return 1;
    unsigned n=(unsigned)strtoul(argv[1],0,0);
    if(fread(r.both,sizeof(r.both),1,stdin)!=1)return 2;
    for(unsigned j=0;j<n;j++){
        MockF time={0};
        unsigned trial;
        if(fread(&trial,sizeof(trial),1,stdin)!=1)return 3;
        time.trial=trial;
        ReceiverF source={&time,receive,pause_one,allowance,send_out};
        speak_f(&source,trial,0xefbbebfe37ef59efull,&council,&r,&s);
        if(!s.valid || time.slot!=samples_f(trial) || time.spoken!=talk_f(trial))return 4;
        if(fwrite(&s,sizeof(s),1,stdout)!=1)return 5;
    }
    return fgetc(stdin)==EOF?0:6;
}
