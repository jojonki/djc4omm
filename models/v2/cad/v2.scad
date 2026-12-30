// djc4omm v2  A04  mm    机 z=0、手前 -Y。出力は印刷する向き。
// v1 の軸・ネジ・センサー支持部をそのまま使う。リングとナットは v1 の STL。
use <../../v1/cad/platter.scad>
use <../../v1/cad/stand.scad>
part = "assembly"; // [assembly,stand,button_cover,platter_base,platter,grip_plate]
$fn=128;
R=84;
inner=26;
outer=54;
wing=23.25;
back=69;
throat=86;           // 手前の凹円の中心まで
wall=3.2;
panel=32.4;
disc_z=11.2;        // 上ベアリング上面から円板まで1.2
disc_t=4;
disc_top=disc_z+disc_t;
split=5.6;
floor_z=2.6;
base_z=22.65;
pcb_x=0;
pcb_y=-39.25;
bolt_points=[[18,54],[72,-23],[60,-71.5]];
// 回転部の固定。スタンドの裏からM3 × 16を4本、プラッター受けにねじ込む
fix_r=26.6;
fix_angles=[-12,48.5,130.5,192]; // 手前の2本は30行基板の奥の辺 (y=-13.2) を避ける
fix_seat=14;         // ねじ頭が当たる高さ
flange=8.5;          // プラッター受けのふちの厚み。ねじが7.35かかる
pad_top=6;           // 床の補強。手前を押したとき、後ろのねじが床を引き上げる
// センサー基板の爪。実物の穴は3.5〜3.6
sensor_hole=3.55;
clip_d=3.4;          // 穴を通る軸
clip_over=0.15;      // 爪の張り出し（片側）
clip_slot=1.4;       // 軸は積層方向に立つので、割りを広げて曲げ応力を下げる
function dir(a)=[cos(a),sin(a)];
function key(a)=R*dir(a-90);
function arc(p,r,a,b,n)=[for(i=[0:n]) p+r*dir(a+(b-a)*i/n)];
// 後ろの円、2個のボタンを囲むカプセル、手前の凹円。各接点で接線を揃える。
side=outer-90+acos((back-wing)/R);
front=(inner+outer)/2-90;
notch=[0,-throat];
v=key(inner)-notch;
neck=atan2(v.y,v.x);
function half(d)=concat(arc([0,0],back-d,90,side,64),
    arc(key(outer),wing-d,side,front,48),
    arc(key(inner),wing-d,front,neck-180,72),
    [for(i=[1:48]) notch+(norm(v)-wing+d)*dir(neck+(90-neck)*i/48)]);
function rim(d)=let(p=half(d)) concat(p,[for(i=[len(p)-2:-1:1]) [-p[i].x,p[i].y]]);
// 各断面 [高さ, 外周からの引き込み]。凹円を残して面取りする。
module shell(rows) {
    n=len(rim(0)); m=len(rows);
    polyhedron(points=[for(r=rows,p=rim(r.y)) [p.x,p.y,r.x]],
        faces=concat([[for(i=[n-1:-1:0]) i]],
        [for(j=[0:m-2],i=[0:n-1]) let(a=j*n+i,b=j*n+(i+1)%n) [a,b,b+n,a+n]],
        [[for(i=[0:n-1]) (m-1)*n+i]]),convexity=8);
}
module keys() { for(a=[-outer,-inner,inner,outer]) translate(key(a)) children(); }
module bolts() { for(p=bolt_points,s=[-1,1]) translate([p.x*s,p.y,0]) children(); }
module fixes() { for(a=fix_angles) translate([fix_r*cos(a),fix_r*sin(a),0]) children(); }
// センサー基板の四隅。割れたピンがすぼまって穴を通り、上で開いて留まる。
// 根元を床に沈めて長くし、曲げのひずみを抑える。基板は外側のL字の台に載る。
module sensor_corner() { for(x=[-1,1],y=[-1,1]) scale([x,y,1]) children(); }
module sensor_rest() {
    sensor_corner() translate([7.4,7.4,1]) cube([5,5,5]);
}
module sensor_bore() { sensor_corner() translate([7.9,7.9,1.2]) cylinder(d=4.3,h=6,$fn=48); }
module sensor_clips() {
    r=clip_d/2; b=sensor_hole/2+clip_over;
    sensor_corner() translate([7.9,7.9,0]) difference() {
        // 爪の下は45°。厚み1.6の基板の上 (z=7.6) で穴のふちに掛かる
        rotate_extrude($fn=64) polygon([[0,1],[r,1],[r,7.55],[b,7.55+b-r],[b,8],[1.2,9.5],[0,9.5]]);
        rotate(45) translate([-3,-clip_slot/2,1.2]) cube([6,clip_slot,9]);
    }
}
module slot(length,d,h) {
    hull() for(y=[-1,1]) translate([0,y*(length-d)/2]) cylinder(d=d,h=h,$fn=24);
}
module cover() {
    difference() {
        union() {
            difference() {
                shell([[split,0.8],[split+0.8,0],[panel-2,0],[panel-1.25,0.2],[panel-0.25,1.2],[panel,1.8]]);
                shell([[split-1,wall],[panel-3,wall]]);
            }
            bolts() translate([0,0,split]) cylinder(d=9,h=panel-2-split);
        }
        // M3 タッピンねじの下穴。表には出さない
        bolts() translate([0,0,split-1]) cylinder(d=2.6,h=13,$fn=48);
        keys() translate([0,0,panel-4]) cylinder(d=30.2,h=6);
        translate([0,0,panel-4]) cylinder(r=30.6,h=6,$fn=256);
        // 指が動く範囲を示す環と、12時の短い目盛り
        rotate_extrude($fn=320) translate([61.1,panel-0.7]) square([1.25,1.5]);
        translate([0,64.7,panel-0.7]) slot(3.6,1.5,1.5);
        // 左奥。下端が開くのでPicoに接続したケーブルを挟まずに閉められる
        translate([-43,38,split-1]) cube([6,32,7]);
    }
}
module stand120() {
    difference() {
        union() {
            difference() {
                shell([[0,4.2],[2.4,1.8],[split-0.65,1.8],[split,2.45]]);
                shell([[floor_z,4.5],[split+1,4.5]]);
            }
            sensor_rest();
            // 中央柱4本。手前の2本は基板の奥の辺 (y=-13.2) を避けて横に寄せる。
            // 中心を太くしてねじを通す。内側46.5はリングのはめ合い
            difference() {
                union() {
                    for(a=[-23,38,120,182]) rotate(a) rotate_extrude(angle=21)
                        translate([22,1]) square([7.25,base_z-1]);
                    fixes() translate([0,0,1]) cylinder(d=10.6,h=base_z-1);
                }
                rotate_extrude($fn=256) polygon([[0,15.3],[23.25,15.3],[23.25,base_z-1],[24.35,base_z+0.1],[0,base_z+0.1]]);
            }
            // 床の補強。内側をセンサー基板の台につなぎ、角に力が集まらないようにする。右側はセンサー線の通り道なので空ける
            translate([0,0,1]) rotate(38) rotate_extrude(angle=152) translate([17,0]) square([21,pad_top-1]);
            bolts() cylinder(d=10,h=split);
            // 奥の出口の内側でUSBを留める。幅2.5の結束バンドを横から通す。
            difference() {
                translate([-44,32,2]) cube([8,8,4.6]);
                translate([-45,34.25,3.2]) cube([10,3.5,1.8]);
            }
            // 接着するマイコン台の位置決め。台の内周に入る
            translate([pcb_x,pcb_y,0])
                for(x=[-1,1],y=[-1,1]) translate([x*35.15,y*16.15,2]) cube([2,2,3],center=true);
        }
        // ボタン端子の下に厚さ1の底を残す。端子の向きを選ばない円形の逃げ。
        keys() translate([0,0,1]) cylinder(d=18,h=floor_z);
        bolts() {
            translate([0,0,-1]) cylinder(d=3.5,h=8,$fn=48);
            translate([0,0,-1]) cylinder(d=7,h=3.6,$fn=64);
        }
        fixes() {
            translate([0,0,-1]) cylinder(d=3.5,h=base_z+2,$fn=48);
            translate([0,0,-1]) cylinder(d=7,h=fix_seat+1,$fn=64);
        }
        sensor_bore();
    }
    sensor_clips();
}
module bearing_plate() {
    // 上下の6804RSに挟まれる厚み3のふち、リング接着面は v1 と同寸。外側だけ厚くしてねじを受ける
    difference() {
        rotate_extrude($fn=256) polygon([[15.3,0],[29.3,0],[29.8,0.5],[29.8,flange-0.5],[29.3,flange],
            [22,flange],[22,9.3],[21.5,9.8],[16.5,9.8],[16.1,9.4],[16.1,3],[15.3,3]]);
        fixes() translate([0,0,-1]) cylinder(d=2.6,h=flange+2,$fn=48);
    }
}
module disc120() {
    // 軸のはめ合いと磁石はv1と同じ。円板の下はカバーから1.45離す。
    intersection() {
        platter();
        translate([0,0,-13]) cylinder(r=11,h=13+disc_z+1);
    }
    translate([0,0,disc_z]) rotate_extrude($fn=320)
        polygon([[0,0],[59.2,0],[60,0.8],[60,disc_t-1],[59,disc_t],[0,disc_t]]);
}
module grip120() {
    // 円周ピッチ約4.5。先端を丸めた短い溝を、互い違いの5帯に配置
    difference() {
        rotate_extrude($fn=320) polygon([[0,0],[59,0],[59,0.8],[58.6,1.2],[0,1.2]]);
        for(i=[0:4]) let(r=20+i*8.1,n=round(2*PI*r/4.5))
            for(j=[0:n-1]) rotate(360*(j+i%2/2)/n) translate([0,r,0.4]) slot(6.8,2.35,2);
        // 中心の短い溝が回転の目印になる
        translate([0,9.5,0.4]) slot(9,2.35,2);
    }
}
if(part=="stand") stand120();
if(part=="button_cover") translate([0,0,panel]) rotate([180,0,0]) cover();
if(part=="platter_base") bearing_plate();
if(part=="platter") translate([0,0,disc_top]) rotate([180,0,0]) disc120();
if(part=="grip_plate") grip120();
if(part=="assembly") {
    stand120();
    translate([pcb_x,pcb_y,floor_z]) import("../stl/mcu_base.stl");
    // 半透明の参照外形。印刷用STLには含めない。
    %translate([pcb_x,pcb_y,8.6]) {
        translate([-44.45,-26.05,0]) cube([88.9,52.1,1]);
        for(s=[-1,1]) {
            translate([-12.7,8.89*s-1.27,1]) cube([50.8,2.54,2.54]);
            for(i=[11:30]) translate([(i-15.5)*2.54,8.89*s,-5]) cylinder(d=0.8,h=5); // 切らないピン
        }
        translate([-12.8,-10.5,3.54]) cube([51,21,1]);
    }
    cover();
    translate([0,0,base_z]) {
        bearing_plate();
        translate([0,0,-6.8]) ring();
        nut();
        disc120();
        translate([0,0,disc_top]) grip120();
    }
    keys() translate([0,0,panel]) { cylinder(d=33.6,h=2.8); cylinder(d=25.5,h=5.6); }
}
