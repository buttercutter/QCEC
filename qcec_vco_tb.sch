v {xschem version=3.4.8RC file_version=1.3}
G {}
K {}
V {}
S {}
F {}
E {}
N -140 -60 -120 -60 {lab=#net1}
N -230 -60 -230 -30 {lab=#net1}
N 140 -60 230 -60 {lab=#net2}
N 230 -60 230 -30 {lab=#net2}
N -230 30 -230 60 {lab=#net3}
N -230 60 -120 60 {lab=#net3}
N 120 60 230 60 {lab=#net4}
N 230 30 230 60 {lab=#net4}
N -160 -0 -120 -0 {lab=#net5}
N 160 -0 190 -0 {lab=#net6}
N -140 -140 -30 -140 {lab=#net1}
N -140 -140 -140 -60 {lab=#net1}
N -230 -60 -140 -60 {lab=#net1}
N 140 -140 140 -60 {lab=#net2}
N 120 -60 140 -60 {lab=#net2}
N 30 -140 140 -140 {lab=#net2}
N -160 -220 -30 -220 {lab=#net5}
N -160 -220 -160 -0 {lab=#net5}
N -190 -0 -160 -0 {lab=#net5}
N 30 -220 160 -220 {lab=#net6}
N 160 -220 160 -0 {lab=#net6}
N 120 -0 160 -0 {lab=#net6}
N -230 60 -230 90 {lab=#net3}
N -230 150 -230 180 {lab=0}
N 230 60 230 90 {lab=#net4}
N 230 150 230 180 {lab=0}
N -400 30 -400 60 {lab=0}
N -400 -60 -230 -60 {lab=#net1}
N -400 -60 -400 -30 {lab=#net1}
N -230 -100 -230 -60 {lab=#net1}
N -160 -260 -160 -220 {lab=#net5}
N 160 -260 160 -220 {lab=#net6}
N 230 -100 230 -60 {lab=#net2}
N -230 -200 -230 -160 {lab=VDD}
N 230 -200 230 -160 {lab=VDD}
N -160 -360 -160 -320 {lab=VGB}
N 160 -360 160 -320 {lab=VGB}
N -480 -180 -480 -150 {lab=0}
N -480 -280 -480 -240 {lab=VDD}
N -650 -180 -650 -150 {lab=0}
N -650 -280 -650 -240 {lab=VGB}
N -350 0 -350 30 {lab=0}
N 360 0 360 30 {lab=0}
N -350 0 -230 0 {lab=0}
N 230 -0 360 -0 {lab=0}
C {sg13g2_pr/sg13_lv_nmos.sym} 210 0 0 0 {name=M2
l=0.13u
w=40u
ng=20
m=3
mm_ok=1
model=sg13_lv_nmos
spiceprefix=X
}
C {sg13g2_pr/sg13_lv_nmos.sym} -210 0 0 1 {name=M1
l=0.13u
w=40u
ng=20
m=3
mm_ok=1
model=sg13_lv_nmos
spiceprefix=X
}
C {code_shown.sym} 330 -400 0 0 {name=s1 only_toplevel=false value="
.lib /foss/pdks/ihp-sg13g2/libs.tech/ngspice/models/cornerMOSlv.lib mos_tt
.include /foss/designs/QCEC/QCEC_tank.cir
.options method=trap reltol=1e-4

.control
    tran 0.2p 2n 0 0.2p
    let vdiff_d = v(net1) - v(net2)
    let vdiff_g = v(net5) - v(net6)

    meas tran t1 when vdiff_d=0 cross=10 td=1n
    meas tran t2 when vdiff_d=0 cross=12 td=1n
    let fosc = 1 / (t2 - t1)
    print fosc

    write qcec_vco_tb.raw v(net1) v(net2) v(net5) v(net6) v(net3) v(net4) vdiff_d vdiff_g
    plot vdiff_d vdiff_g
.endc
"}
C {capa.sym} 0 -140 1 1 {name=CD
m=1
value=2f
footprint=1206
device="ceramic capacitor"}
C {capa.sym} 0 -220 1 1 {name=CG
m=1
value=2f
footprint=1206
device="ceramic capacitor"}
C {ind.sym} -230 120 0 0 {name=L1
m=1
value=50n
footprint=1206
device=inductor}
C {gnd.sym} -230 180 0 0 {name=l2 lab=0}
C {ind.sym} 230 120 0 0 {name=L3
m=1
value=50n
footprint=1206
device=inductor}
C {gnd.sym} 230 180 0 0 {name=l4 lab=0}
C {isource.sym} -400 0 0 1 {name=I0 value="PULSE(0 1m 5p 2p 2p 5p 100n)"}
C {gnd.sym} -400 60 0 0 {name=l5 lab=0}
C {ind.sym} -230 -130 0 0 {name=L6
m=1
value=50n
footprint=1206
device=inductor}
C {ind.sym} 230 -130 0 0 {name=L7
m=1
value=50n
footprint=1206
device=inductor}
C {ind.sym} -160 -290 0 0 {name=L8
m=1
value=50n
footprint=1206
device=inductor}
C {ind.sym} 160 -290 0 0 {name=L9
m=1
value=50n
footprint=1206
device=inductor}
C {lab_wire.sym} -230 -200 0 0 {name=p1 sig_type=std_logic lab=VDD}
C {lab_wire.sym} 230 -200 0 0 {name=p2 sig_type=std_logic lab=VDD}
C {lab_wire.sym} -160 -360 0 0 {name=p3 sig_type=std_logic lab=VGB}
C {lab_wire.sym} 160 -360 0 0 {name=p4 sig_type=std_logic lab=VGB}
C {gnd.sym} -480 -150 0 0 {name=l10 lab=0}
C {vsource.sym} -480 -210 0 0 {name=VDD value=1.2 savecurrent=false}
C {lab_wire.sym} -480 -280 0 0 {name=p5 sig_type=std_logic lab=VDD}
C {gnd.sym} -650 -150 0 0 {name=l11 lab=0}
C {vsource.sym} -650 -210 0 0 {name=VGB value=1.0 savecurrent=false}
C {lab_wire.sym} -650 -280 0 0 {name=p6 sig_type=std_logic lab=VGB}
C {gnd.sym} -350 30 0 0 {name=l12 lab=0}
C {gnd.sym} 360 30 0 0 {name=l13 lab=0}
C {QCEC_tank_swap.sym} 0 0 0 0 {name=Xtank1}
