#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "wave.h"
#include "land.h"
#include "recur.h"
#include "late.h"
#include "origin/soutok/register.h"
static int safe(void){return 0;}
static RegisterE result;
static PoolE pool;
int main(int argc,char **argv){
    if(argc!=2)return 1;
    int rc=build_e(&result,&pool,0xefbbebfe37ef59efull,(uint32_t)strtoul(argv[1],0,0),safe);
    fprintf(stderr,"register rc=%d bytes=%zu all=%u admitted=%u moves=%u pairs=%u q=%u closure=%u cache=%u\n",
        rc,sizeof(result),result.n,result.admitted,result.functions,result.meanings,result.readings,result.span,pool.n);
    if(rc)return rc;
    return fwrite(&result,sizeof(result),1,stdout)==1?0:20;
}
