/* One wet state before each question. The observation log is separate
 * from the only state passed to play32c. Never send the weather or the
 * log until a word has been chosen and has produced its answer. */
static Writer32 *scribe;
static Volume32 *catalogue;
static uint32_t volume_id,card_id,card_stage;
static Reading32 record32c;
static Water water32c;
static int deal32c(void){
    if(check_heat())return 1;
    uint32_t random_value=0;
    for(unsigned j=0;j<8;j++){
        random_value=hardware_draw();
        if(random_value>=16)break;
    }
    if(random_value<16)return 2;
    memset(&record32c,0,sizeof(record32c));
    record32c.weather=random_value&3u;
    record32c.age=1000000u+((random_value>>2)&3u);
    Water w=past54(inherited,record32c.weather);
    for(unsigned j=0;j<record32c.age;j++){
        if(!(j&4095u) && check_heat())return 3;
        advance(&w,inherited,0);
    }
    water32c=w;
    return check_heat()?4:0;
}
static uint32_t answer32c(unsigned word){
    const Dictionary32 *d=&catalogue->dictionary;
    record32c.word=word;
    record32c.n=play32c(record32c.log,inherited,water32c,d->lo,d->hi,d->width,d->delay,word);
    water32c=record32c.log[record32c.n-1];
    return !!(water32c.now&BAY32);
}
