
uniform float rail_distance = 0.0;
const vec2 axle_centres[10] = vec2[10](
    vec2(-1.12,.45), vec2(-.12,.45), vec2(.88,.45), vec2(1.76,.218),
    vec2(2.4,.218), vec2(-2.19,.276), vec2(-1.24,.213), vec2(-.73,.213),
    vec2(.73,.213), vec2(1.24,.213));
void roll_train(inout vec3 v, inout vec3 n, inout vec3 t, inout vec3 b, float marker) {
    int tag=int(round(marker));
    if(marker<.98 || tag<=0 || tag>13 || abs(rail_distance)<.00001){return;}
    float a = 0.;
    vec2 pivot = vec2(0.);
    vec2 move = vec2(0.);
    if(tag<=10) {
        pivot=axle_centres[tag-1];
        a=-rail_distance/pivot.y;
    } else {
        float initial = -.79 + (v.z>0. ? 1.570796327 : 0.);
        float angle = initial-rail_distance/.45;
        vec2 q0=.194*vec2(cos(initial),sin(initial));
        vec2 q=.194*vec2(cos(angle),sin(angle));
        move=q-q0;
        if(tag==12){
            pivot=axle_centres[1]+q0;
            a=asin(q0.y/1.68)-asin(q.y/1.68);
        }
        if(tag==13){
            move=vec2(move.x+sqrt(1.68*1.68-q.y*q.y)-sqrt(1.68*1.68-q0.y*q0.y),0.);
        }
    }
    mat2 rot=mat2(vec2(cos(a),sin(a)),vec2(-sin(a),cos(a)));
    v.xy=pivot+rot*(v.xy-pivot)+move;
    n.xy=rot*n.xy;
    t.xy=rot*t.xy;
    b.xy=rot*b.xy;
}
