#include <initializer_list>
#include "drag_clock.h"
#include <cassert>
#include <cstdio>
int main(){
    constexpr long long hz=10000000;
    for(int rate:{60,125,200,250,500,1000,1500,2000}){
        DragClock d;
        d.begin(hz,hz,false);
        int x=0,y=0;
        for(int i=1;i<=rate;++i){
            d.begin(hz+hz*i/rate,hz,true);
            x+=d.step(0,2,10,hz); y+=d.step(1,4,1,hz);
        }

        assert(x==2000 && y==200);
        d.begin(hz*3,hz,true); assert(d.step(0,2,10,hz)==10);
        d.begin(hz*3+40000,hz,true); assert(d.step(0,2,1,hz)==0);
        d.begin(hz*3+44000,hz,true); assert(d.step(0,6,5,hz)==0);
        d.begin(hz*3+45000,hz,false); assert(d.step(0,6,1,hz)==1);
    }
    DragClock d;
    d.begin(hz,hz,false);
    d.begin(hz+hz/25,hz,true);
    assert(d.step(0,2,10,hz)==50);
    puts("Right-drag timing verified at 60 to 2000 polls/s");
}
