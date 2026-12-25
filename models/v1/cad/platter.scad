// djc4omm v1 / プラッター側の部品 / mm
// 座標はプラッター受けの裏面を z=0 とした組立状態。ベアリング上 z=3〜10、ベアリング下 z=-7〜0。
part = "platter";     // [platter, grip_plate, platter_base, ring, nut]
hub = 20.1;           // プラッターの軸径（6804RS の内輪 20 に実物でぴったり）
seat = 32.2;          // 外輪 32 が入る穴（実物でぴったり）
ring_od = 46.4;       // リングの外径。スタンドの中央柱の内側 46.5 に実物でぴったり
magnet_d = 4;
magnet_pocket = 1;    // 磁石（厚み2）を埋める深さ
top = 17.4;           // プラッターの上面
hub_end = -11.5;      // 軸の先
pitch = 3;            // ネジ山の間隔
ecc = 0.5;            // ネジ山の高さは 2*ecc
thread_r = 8.5;
clearance = 0.2;      // ナットの隙間（半径）
plate_r = 74;         // 溝プレートの半径。プラッターの上の平らな部分と同じ
plate_base = 0.4;     // 溝の下の底（2層）
plate_rim = 3;        // 外周の切れ目のない輪の幅
grip_r0 = 18;         // これより内側は平ら
grip_bands = 8;
grip_pitch = 4.5;     // 溝の間隔（帯の中央）。見本を触って決定
grip_depth = 0.8;
grip_open = 0.54;     // 間隔のうち溝の割合
grip_land = 0.9;      // 帯と帯の間の平らな輪
grip_band = (plate_r - plate_rim + grip_land/2 - grip_r0)/grip_bands;
$fn = 128;

// 円を中心からずらしてねじると、丸いネジ山になる（右ネジ）。
module thread(r, z0, z1) {
    translate([0,0,z0]) rotate(360*z0/pitch)
        linear_extrude(z1-z0, twist=-360*(z1-z0)/pitch, slices=ceil((z1-z0)*10)) translate([ecc,0]) circle(r);
}
// プラッター。軸は2個のベアリングを通り、先にネジ山と磁石のくぼみがある
module platter() {
    difference() {
        union() {
            rotate_extrude($fn=256) polygon([[0,top],[74,top],[75,top-1],[75,top-5],[74,top-6],[11,top-6],[11,10],
                [hub/2,10],[hub/2,3.3],[hub/2-0.2,3],[hub/2-0.2,0],[hub/2,-0.3],[hub/2,-6],[hub/2-0.5,-6.5],[0,-6.5]]);
            intersection() {
                thread(thread_r, hub_end, -6.4);
                translate([0,0,hub_end]) cylinder(r1=8, r2=20, h=12);
            }
        }
        translate([0,0,hub_end-1]) cylinder(d=magnet_d+0.3, h=magnet_pocket+1);
    }
}
// 溝プレート。プラッターの上に貼る薄い円板。指は円周方向に滑るので、短い放射状の溝を帯ごとに並べる。
// 帯ごとに本数を変え、どの半径でも溝の間隔をほぼ grip_pitch にする。
function polar(r, a) = [r*cos(a), r*sin(a)];
module grip_plate() {
    h = plate_base + grip_depth;
    difference() {
        rotate_extrude($fn=256) polygon([[0,0],[plate_r,0],[plate_r,h-0.4],[plate_r-0.4,h],[0,h]]);
        translate([0,0,plate_base]) linear_extrude(2) for (i=[0:grip_bands-1]) {
            r0 = grip_r0 + i*grip_band + grip_land/2;
            r1 = r0 + grip_band - grip_land;
            n = round(2*PI*(r0+r1)/2/grip_pitch);
            w = 360/n*grip_open/2;
            for (k=[0:n-1]) rotate(k*360/n) polygon([polar(r0,-w), polar(r1,-w), polar(r1,w), polar(r0,w)]);
        }
    }
}
// プラッター受け。回らない円盤。厚み3のふちを2個のベアリングの外輪で挟む
module platter_base() {
    rotate_extrude($fn=256) polygon([[15.3,0],[81.45,0],[82,0.55],[82,3.4],[81.4,4],[60,4],[60,9.5],[59.5,10],[44.5,10],[44,9.5],[44,4],
        [22,4],[22,9.3],[21.5,9.8],[seat/2+0.4,9.8],[seat/2,9.4],[seat/2,3],[15.3,3]]);
}
// リング。ベアリング下の外輪を囲み、プラッター受けの裏に接着する。ベアリングより0.2低い
module ring() {
    difference() {
        cylinder(d=ring_od, h=6.8);
        translate([0,0,-1]) cylinder(d=seat, h=9);
        translate([0,0,-0.01]) cylinder(d1=seat+1, d2=seat, h=0.5);
        size_mark(ring_od, 6.8);
    }
}
// ナット。内輪だけを押す
module nut() {
    difference() {
        union() {
            translate([0,0,hub_end]) cylinder(r=13, h=3.9);
            translate([0,0,-7.7]) cylinder(r=11, h=0.7);
        }
        thread(thread_r+clearance, hub_end-0.3, -6.7);
        translate([0,0,hub_end-0.01]) cylinder(r1=10, r2=8.6, h=1);
        for (a=[0:45:359]) rotate(a) translate([14,0,hub_end-1]) cylinder(d=5, h=6);
    }
}
// 直径の数字（XX.X）を上面に彫る。フォントを使わず線で描く。0〜9 のうち 1 は使わない
module size_mark(diameter, top) {
    p = [[-0.96,1.48],[0.96,1.48],[-0.96,0],[0.96,0],[-0.96,-1.48],[0.96,-1.48]];
    e = [[0,1],[1,3],[3,5],[4,5],[2,4],[0,2],[2,3]];
    seg = [[0,1,2,3,4,5],[],[0,1,6,4,3],[0,1,6,2,3],[5,6,1,2],[0,5,6,2,3],[0,5,4,3,2,6],[0,1,2],[0,1,2,3,4,5,6],[0,1,2,3,5,6]];
    d = round(diameter*10);
    digits = [floor(d/100), floor(d/10)%10, -1, d%10];
    angles = [-13.4, -2.8, 5.3, 13.4];
    translate([0,0,top-0.6]) linear_extrude(0.7) for (i=[0:3]) rotate(angles[i]) translate([0,-19])
        if (digits[i] == -1) translate([0,-1.3]) circle(d=1, $fn=24);
        else for (s=seg[digits[i]]) hull() for (q=e[s]) translate(p[q]) circle(r=0.32, $fn=16);
}
// 印刷する向きで書き出す
if (part == "platter") translate([0,0,top]) rotate([180,0,0]) platter();
if (part == "grip_plate") grip_plate();
if (part == "platter_base") platter_base();
if (part == "ring") ring();
if (part == "nut") translate([0,0,-hub_end]) nut();
