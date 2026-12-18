#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "wave.h"
#include "land.h"
#include "recur.h"
#include "origin/soutok/raining.h"
#include "origin/soutok/riverproof.h"
static Rain32 book;
static RainExtra extra;
static Rails32 rails;
static unsigned limit,checks;
static int control(void){return ++checks>=limit;}
int main(int argc,char **argv){
    if(argc!=2 && argc!=3)return 1;
    limit=argc==3?(unsigned)strtoul(argv[2],0,0):0xffffffffu;
    if(argv[1][0]=='G'){
        int rc=rain_extra(&extra,&rails,0xefbbebfe37ef59efull,(uint32_t)strtoul(argv[1]+1,0,0),control);
        fprintf(stderr,"rainG rc=%d bytes=%zu checks=%u\n",rc,sizeof(extra),checks);
        if(rc)return rc;
        return fwrite(&extra,sizeof(extra),1,stdout)==1?0:20;
    }
    int rc=rain32(&book,&rails,0xefbbebfe37ef59efull,(uint32_t)strtoul(argv[1],0,0),control);
    fprintf(stderr,"rain rc=%d bytes=%zu cases=%u peak=%u valid=%u meanings=%u checks=%u\n",
        rc,sizeof(book),book.count,book.peak,book.valid,book.distinct,checks);
    if(rc)return rc;
    return fwrite(&book,sizeof(book),1,stdout)==1?0:20;
}
