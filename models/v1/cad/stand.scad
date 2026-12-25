// djc4omm v1 / スタンド / mm
// プラッター受けの裏のリングを中央柱の内側へ落とし込み、磁石とセンサーのチップの中心を合わせる。
floor_t = 3;
wire_space = 3;       // センサー基板から床まで。床の溝（3）と合わせて机まで6。曲げたピンと線が通る
ring_r = 23.2;        // リングの外半径
fit = 0.05;           // リングと中央柱の隙間（半径）
gap = 1.0;            // 磁石とチップの隙間
magnet_t = 2;
chip_t = 1.55;        // チップの高さ
pcb_t = 1.6;
hole_pitch = 15.8;    // 基板の穴の間隔
hub_end = -10.5;      // 磁石の上面。プラッター受けの裏が0
seat = hub_end - magnet_t - gap - chip_t - pcb_t;  // 基板の裏
H = floor_t + wire_space - seat;                   // プラッター受けの裏までの高さ（22.65）
$fn = 96;

// 基板の四隅を支える柱と、穴に入るピン
module pcb_posts() {
    for (x=[-1,1], y=[-1,1]) scale([x,y,1]) {
        translate([6.4,6.4,1]) cube([4.6,4.6,H+seat-1]);
        translate([hole_pitch/2, hole_pitch/2, H+seat-1]) rotate_extrude()
            polygon([[0,0],[1.55,0],[1.55,pcb_t+1.3],[1.15,pcb_t+1.9],[0,pcb_t+1.9]]);
    }
}
module stand() {
    ri = ring_r + fit;
    pcb_posts();
    // 十字の溝に、横へ出した線を沈める
    difference() {
        cylinder(r=34, h=floor_t);
        for (a=[0,90]) rotate(a) translate([-28,-6.2,-1]) cube([56,12.4,9]);
    }
    // 中央柱。線を前後左右へ出せるよう斜め45°に置く
    for (i=[0:3]) rotate(90*i+34) rotate_extrude(angle=22)
        polygon([[ri,1],[ri+6,1],[ri+6,H],[ri+1,H],[ri,H-1]]);
    difference() { cylinder(r=80, h=floor_t); translate([0,0,-1]) cylinder(r=68, h=9); }
    for (i=[0:5]) rotate(30+60*i) {
        translate([30,-6,0]) cube([42,12,floor_t]);
        translate([73,0,0]) cylinder(d=13, h=H);   // 外柱
    }
}
stand();
