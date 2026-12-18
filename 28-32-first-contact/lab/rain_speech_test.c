/* A different enumeration of the strict 32H question. Use complete water
   fields, not future equivalence classes. Every nonempty word acts on
   exactly these states, with the observed bit fixed by its destination.
   Reduce neither maps nor phases by their labelled behavior. */
#include <stdio.h>
#include <stdint.h>
#include <string.h>
#include <stdlib.h>
#include "wave.h"

enum { STATES=32, ACTIONS=8192, SLOTS=32768, SINGLE_B=1, SINGLE_F=2, LONGER=4 };
static Water water[STATES];
static unsigned n;
static uint8_t next[2][STATES],d8[STATES];
static void graph(unsigned code) {
    uint64_t event[16]={0};
    const int taps[]={40,23,45,18};
    for(int i=0;i<4;i++)event[(code>>(12-4*i))&15]|=1ull<<taps[i];
    n=1;
    for(unsigned k=0;k<n;k++){
        d8[k]=(water[k].now>>59)&1;
        for(int x=0;x<2;x++){
            Water w=water[k];
            for(int t=0;t<16;t++)
                advance(&w,0xefbbebfe37ef59efull,event[t]|((t==0||t==12)?1ull<<(1+4*x):0));
            unsigned j=0;
            while(j<n&&memcmp(&w,water+j,sizeof w))j++;
            if(j==n){if(n==STATES)abort();water[n++]=w;}
            next[x][k]=(uint8_t)j;
        }
    }
}

typedef struct {uint8_t to[STATES],kind;} Map;
static Map letters[ACTIONS];
static int slots[SLOTS],count;
static void intern(const uint8_t *f,unsigned kind){
    uint32_t index=14938759u;
    for(unsigned k=0;k<n;k++)index=33u*index+f[k];
    index&=SLOTS-1;
    while(slots[index]){
        Map *m=letters+slots[index]-1;
        if(!memcmp(f,m->to,n)){m->kind|=kind;return;}
        index=(index+1)&(SLOTS-1);
    }
    if(count==ACTIONS)abort();
    Map *m=letters+count;
    memcpy(m->to,f,n);m->kind=(uint8_t)kind;
    slots[index]=++count;
}
static void all_maps(void){
    memset(slots,0,sizeof slots);count=0;
    intern(next[0],SINGLE_B);intern(next[1],SINGLE_F);
    for(int i=0;i<count;i++)for(int x=0;x<2;x++){
        uint8_t f[STATES];
        for(unsigned j=0;j<n;j++)f[j]=next[x][letters[i].to[j]];
        intern(f,LONGER);
    }
}
static int check(int a,int b){
    const uint8_t *f[2]={letters[a].to,letters[b].to};
    uint8_t seen[STATES]={0},q[STATES];
    unsigned end=0;
    for(int i=0;i<4;i++){
        int s=f[i&1][f[i>>1][0]];
        if(seen[s])return -1;
        seen[s]=4+i;q[end++]=s;
    }
    /* The directly observed first four pairs must be either signed
       (older, recent) or signed (recent, older). */
    int base[2]={d8[f[0][q[0]]],d8[f[1][q[0]]]};
    int swap=d8[f[0][q[1]]]^base[0];
    for(unsigned k=0;k<end;k++){
        unsigned h=seen[q[k]]&3;
        for(int x=0;x<2;x++){
            int y=f[x][q[k]];
            int ask=(h>>(x^swap^1))&1;
            if(d8[y]!=(ask^base[x]))return -1;
            int dest=4+2*(h&1)+x;
            if(!seen[y]){seen[y]=(uint8_t)dest;q[end++]=(uint8_t)y;}
            if(seen[y]!=dest)return -1;
        }
    }
    return swap+2*base[0]+4*base[1];
}
int main(void){
    uint64_t checks=0;
    int peak=0,maxstates=0;
    for(unsigned code=0;code<=65535;code++){
        graph(code);
        if(n<4)continue;
        all_maps();
        if(count>peak)peak=count;
        if((int)n>maxstates)maxstates=(int)n;
        int valid=0;
        for(int a=0;a<count;a++)for(int b=0;b<count;b++)if(a!=b){
            checks++;
            int law=check(a,b);
            if(law<0)continue;
            int x=letters[a].kind,y=letters[b].kind;
            if(!((x==SINGLE_B && y==LONGER)||(y==SINGLE_B && x==LONGER))){
                fprintf(stderr,"unexpected word length %04x %d %d\n",code,x,y);
                return 1;
            }
            valid|=1<<law;
        }
        if(valid)printf("%04x %d\n",code,valid);
    }
    printf("pairs %llu peak %d states %d\n",(unsigned long long)checks,peak,maxstates);
    return 0;
}
