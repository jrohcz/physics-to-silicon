#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "wave.h"
#include "land.h"
#include "recur.h"
#include "late.h"
static int ok(void){return 0;}
int main(void){
    static Census c;
    Search32 r;
    birth32(&r,&c,6,0);
    for(unsigned k=0;k<367;k++)try32(&r,NULL);
    if(!r.sea || r.record->first_at!=367 || r.record->first!=r.sea)return 2;
    static Volume32 v;
    static Writer32 w;
    int rc=read32c(&w,&v,r.sea,ok);
    if(rc)return 10+rc;
    return fwrite(&v,1,sizeof(v),stdout)==sizeof(v)?0:1;
}
