#pragma once
// Match the feel of roughly 200 input polls per second without throttling the game.
struct DragClock {
    static constexpr int reference = 200;
    long long last=0, fraction[2]={}, elapsed=0;
    int sign[2]={};
    void begin(long long now,long long hz,bool continuous){
        // A new drag gets one immediate step. Drop time spent paused or unfocused.
        elapsed=now-last;
        if(!continuous || !last || elapsed<0 || elapsed>hz/20){
            *this=DragClock{};
            elapsed=hz/reference;
        }
        last=now;
        if(elapsed>hz/40)elapsed=hz/40;
    }
    int step(int axis,int direction,int distance,long long hz){
        if(direction!=sign[axis] || !distance)fraction[axis]=0;
        sign[axis]=direction;
        long long sum=fraction[axis]+distance*elapsed*reference;
        fraction[axis]=sum%hz;
        return int(sum/hz);
    }
};
