// djc4omm v1 / ボタン側の部品、マイコン台、ケーブルホルダー / mm
// ボタン台は、スタンド(stand.scad)の手前(-Y)に2か所の爪で上から引っ掛ける。
part = "button_base"; // [button_base, button_cover, mcu_base, cable_holder]
R = 110;              // プラッターの中心からボタンの中心まで
pitch = 42;           // ボタンの間隔
button_hole = 30.2;   // QANBA Gravity KS 30 mm に実物でぴったり
panel_t = 3;          // パネルの厚み（ボタンのツメで挟む部分）
panel_top = 34.5;     // 机からパネル上面まで。押す面は5.6上の40.1
floor_t = 3;
ring_in = 68;         // スタンドの外輪の内側と外側の半径
ring_out = 80;
clip_fit = 0.05;      // 外輪と爪の隙間（片側）
$fn = 96;
w = 23;               // ボタンの中心からボタンカバーの外周まで
wall = 2.4;
fit = 0.07;           // ボタン台のふちとボタンカバーの隙間
step = 2*asin(pitch/2/R);

// ボタンの列に沿った、端の丸い帯。h は中心線からの幅
module band(h) {
    a = 1.5*step;
    polygon([for (i=[-40:40]) (R+h)*[sin(a*i/40), -cos(a*i/40)],
             for (i=[40:-1:-40]) (R-h)*[sin(a*i/40), -cos(a*i/40)]]);
    for (s=[-1,1]) rotate(s*a) translate([0,-R]) circle(r=h);
}
// 配線をプラッターの下へ通す切り欠き
module wire_gap(z0, z1) {
    translate([0,0,z0]) linear_extrude(z1-z0)
        polygon(concat([for (i=[-10:10]) 82*[sin(1.6*i), -cos(1.6*i)]], [for (i=[10:-1:-10]) 98*[sin(1.6*i), -cos(1.6*i)]]));
}
module button_base() {
    linear_extrude(floor_t) difference() {
        union() {
            band(w);
            polygon(concat([for (i=[-20:20]) 79*[sin(1.6*i), -cos(1.6*i)]], [for (i=[20:-1:-20]) 92*[sin(1.6*i), -cos(1.6*i)]]));
        }
        band(13);     // 端子と配線の逃げ
        circle(r=ring_out+clip_fit, $fn=256);
    }
    // スタンドの外輪をまたぐ爪。外柱(正面)と腕を避けて左右20°に置く
    for (s=[-1,1]) rotate(20*s) difference() {
        intersection() {
            translate([-8,-90,0]) cube([16,40,6.3]);
            difference() { cylinder(r=85, h=9, $fn=256); translate([0,0,-1]) cylinder(r=64.5, h=12, $fn=256); }
        }
        translate([0,0,-1]) difference() {
            cylinder(r=ring_out+clip_fit, h=floor_t+0.3+1, $fn=256);
            translate([0,0,-1]) cylinder(r=ring_in-clip_fit, h=12, $fn=256);
        }
    }
    // ボタンカバーの内側に入るふち
    difference() {
        translate([0,0,floor_t-0.5]) linear_extrude(5.5) difference() { band(w-wall-fit); band(w-wall-fit-2); }
        wire_gap(floor_t, 20);
    }
}
// 上面を下にして印刷する。
module button_cover() {
    translate([0,0,panel_top]) rotate([180,0,0]) difference() {
        union() {
            difference() {
                translate([0,0,floor_t]) linear_extrude(panel_top-floor_t-0.6) band(w);
                translate([0,0,-1]) linear_extrude(panel_top-panel_t+1) band(w-wall);
            }
            for (i=[0:2]) translate([0,0,panel_top-0.6+0.2*i-0.01]) linear_extrude(0.21) band(w-0.2*(i+1));
        }
        for (k=[-1.5:1.5]) rotate(k*step) translate([0,-R,panel_top-panel_t-1]) cylinder(d=button_hole, h=panel_t+2);
        wire_gap(-1, 20);
    }
}
// マイコン台。Pico 2 (51x21) を表向き(ピンは下)、USBを奥(+Y)へ向け、スタンドの右の腕2本の間に置く。
// 基板もUSBのプラグもスタンドの輪の内側に収まる。腕2本を上からまたぐ爪で付く。
// 座標は組み立てた位置（スタンドと同じ）。基板まわりだけ local() の中で「+X がUSB側」として描く。
mcu_z = 14;           // 基板の下面の高さ。ピン(約8.6)の先が、腕をまたぐ橋(5)の上に来る
mcu_x = 36.25;        // local() での基板の内側の端
mcu_cx = 49;          // スタンドの中心から基板の中心線まで
mcu_shift = 61.65;    // local() のXの中央
arm_w = 12;           // スタンドの腕の幅
bridge_z = 3.05;      // 腕の上に載る高さ
bridge_t = 1.95;
module local() { translate([mcu_cx, -mcu_shift, 0]) rotate(90) children(); }
module b(x0, xe, y0, ye, z0, ze) translate([x0,y0,z0]) cube([xe-x0, ye-y0, ze-z0]);
module mcu_base() {
    x1 = mcu_x + 51 + 0.15;      // USB側の壁の内面
    top = mcu_z + 1.25;          // 基板(厚み1)の上の押さえの高さ
    e = arm_w/2 + clip_fit;
    difference() {
        union() {
            // 腕の間の底
            difference() {
                local() b(34.7, x1+1.2, -12.3, 12.3, 0, 1.6);
                for (s=[-1,1]) rotate(30*s) b(0, 90, s>0 ? -e : -40, s>0 ? 40 : e, -1, 3);
            }
            for (s=[-1,1]) rotate(30*s) b(45, 64, -e-2.4, e+2.4, 0, bridge_z+bridge_t);   // 腕をまたぐ爪
            local() {
                b(x1, x1+1.2, -5, 5, 0, mcu_z-1.8);               // USBの下の壁
                b(34.75, mcu_x-0.15, -3.6, 3.6, 0, mcu_z+0.9);    // 内側の壁（USBを挿す力を受ける）
                b(mcu_x-0.4, 38.5, -3.6, 3.6, 0, mcu_z);          // 基板を載せる台
                for (s=[0,1]) mirror([0,s,0]) {
                    difference() {
                        b(34.7, x1+1.2, 10.65, 12.3, 0, mcu_z+0.8);   // 横の壁
                        if (s==0) b(49, 58, 10, 13, 5, 30);           // センサーの線の出口
                    }
                    b(x1, x1+1.2, 4.6, 12.3, 0, top+1);           // USB側の壁
                    b(84.9, x1+0.1, 4.6, 7.2, 0, mcu_z);
                    translate([0,7.2,0]) rotate([90,0,0]) linear_extrude(2.6)     // 固定の押さえ
                        polygon([[x1+0.1,top],[x1-0.8,top],[x1-0.8,top+0.4],[x1+0.1,top+1]]);
                    // 内側のしなる押さえ。その外側(7.4〜10.65)はボタンの線の出口
                    translate([0,7.4,0]) rotate([90,0,0]) linear_extrude(3.2)
                        polygon([[35,1],[36.05,1],[36.05,top],[mcu_x+0.65,top],[mcu_x+0.65,top+0.3],[35.8,top+1.6],[35,top+1.6]]);
                }
            }
        }
        for (s=[-1,1]) rotate(30*s) b(0, 90, -e, e, -1, bridge_z);    // 腕の通る溝
    }
}
// ケーブルホルダー。スタンドの腕にも輪にも上から付く（長さが短いので、輪の丸みは爪の隙間に収まる）。
// 断面を描いて寝かせて印刷する。しなる部分が層の向きと合い、折れにくい。
// 横の座標は、輪に付けたとき + が外側。左の口は細い線、右の溝はUSBケーブル。
holder_l = 6;         // 線に沿った長さ
usb_w = 4.6;          // USBケーブルの溝の幅
usb_mouth = 3;        // 溝の口の幅
module cable_holder() {
    e = arm_w/2 + clip_fit;
    d = bridge_z + 2;            // 床の上面
    h = d + 8;                   // USBの溝の壁の上
    o = 7.95;                    // 外側の面
    u1 = o - 1.1; u0 = u1 - usb_w; m = (usb_w - usb_mouth)/2;
    linear_extrude(holder_l) offset(r=-0.3) offset(delta=0.3) union() {
        translate([-o, bridge_z]) square([2*o, d-bridge_z]);
        translate([e, 0.2]) square([o-e, d-0.2]);
        translate([-o, 0.2]) square([o-e-0.03, d-0.2]);    // 輪の丸みの分だけ隙間を足す
        // USBの溝。口の出っ張りを押し広げて入れる
        polygon([[u1,d-0.1],[u1,h-2.2],[u1-m,h-1.4],[u1-m,h-1],[u1,h],[o,h],[o,d-0.1]]);
        polygon([[u0,d-0.1],[u0,h-2.2],[u0+m,h-1.4],[u0+m,h-1],[u0,h],[u0-1.1,h],[u0-1.1,d-0.1]]);
        // 線の口。しなるふたの先を1本ずつ押し下げて入れる
        polygon([[-o,d-0.1],[-o,d+6.3],[-o+1.1,d+6.3],[u0-1.9,d+5.1],[u0-1.8,d+3.9],[u0-2.4,d+3.9],[u0-2.9,d+4.2],[-o+1.1,d+5.2],[-o+1.1,d-0.1]]);
    }
}
if (part == "button_base") button_base();
if (part == "button_cover") button_cover();
if (part == "mcu_base") mcu_base();
if (part == "cable_holder") cable_holder();
