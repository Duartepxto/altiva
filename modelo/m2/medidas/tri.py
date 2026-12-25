"""Named points of the body, triangulated from marks in zoomed photographs -> tri.json (metres; y is the distance from the centre line)."""
import json
import os
import re
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from measure import tri  # noqa: E402

CROP = {"S1": "S@4/510/700", "S2": "S@4/790/650", "S3": "S@4/1050/690", "A1": "A@2.6/520/580", "C1": "C@3.4/370/630", "I1": "I@3.4/370/680",
        "D1": "D@3/760/700", "E1": "E@3.2/320/620", "I2": "I@2.4/760/520"}
# One mark per view: crop x y; a trailing r says the mark lies on the car's right
MARKS = """
hood_lamp   A1 960 122; C1 703 240; I1 650 336; F 968 380; G 983 412
hood_rear   S1 1035 207; I2 335 505; F 985 245; G 1013 285
duct_it     A1 738 512; C1 497 508; I1 460 615; F 918 592; G 922 625
duct_ot     A1 1160 462; C1 762 495; I1 714 615; F 1108 560; G 1122 600; S1 192 543
duct_ob     A1 1162 742; C1 760 703; I1 722 808; F 1103 712; G 1120 755; S1 192 712
duct_ib     A1 760 768; C1 490 693; I1 462 775; F 922 733; G 930 775
open_it     A1 850 520; C1 580 515; F 950 588; G 960 630
open_ot     A1 1158 480; C1 760 505; F 1090 578; G 1118 612
open_ob     A1 1158 690; C1 760 665; F 1090 695; G 1105 738
open_ib     A1 860 702; C1 580 657; F 950 696; G 960 740
kid_it      A1 338 228; C1 302 283; I1 250 330; F 620 430; G 620 463
kid_ot      A1 650 222; C1 470 290; I1 420 387; F 856 424; G 860 462
kid_om      A1 657 330; C1 470 368; I1 420 480; F 858 487; G 862 522
kid_ob      A1 560 395; C1 420 417; I1 395 492; F 820 531; G 815 564
kid_ib      A1 345 399; C1 303 408; I1 250 447; F 620 533; G 620 566
low_top     C1 490 518; F 892 598; G 900 640
low_bot     C1 487 672; F 890 718; G 898 762
arch_seam   S1 460 410; C1 1105 315; I1 1015 385
lamp_seam   S1 362 372; C1 970 272; I1 903 375
bump_bot    S1 350 742; C1 965 722; I1 920 797
sill_f      S1 835 762; I 612 650; T 312 592
door_ft     S1 1048 277; I2 372 540; T 402 402
belt_f      S2 50 430; I2 385 530
belt_r      S2 875 390; I2 768 412; D 422 347; T 734 368
dlo_top_b   S2 925 160; I2 735 255; D 487 243
qg_low      S3 335 225; I2 912 372; D 560 330
qg_tip      S3 408 160; I2 938 312; D 591 297
roof_f      S2 410 165; I2 487 297; F 860 88
handle_f    S2 663 490; I2 708 517; T 653 410
rearfl      S3 0 565; I2 850 603; T 775 492
bump_seam   S3 612 473; D1 0 495; E1 1175 470 r
trunk_c     D1 383 300; E1 657 218 r; S3 955 240; B 247 285; H 207 243
trunk_g     D1 207 245; E1 952 122 r; S3 672 178
trunk_l     D1 415 357; E1 612 288 r; B 245 340; H 212 308
spoil_e     D1 352 288; E1 714 198 r; B 252 278; H 212 243
lamp_i      D1 490 393; E1 532 327 r; B 312 381; H 279 354
lamp_il     D1 447 462; E1 570 407 r; B 275 432; H 240 407
lamp_pk     D1 290 345; E1 735 277 r; B 190 330; H 150 303
lamp_f      D1 183 395; E1 882 352 r; S3 850 345
lamp_fl     D1 200 460; E1 852 424 r; S3 885 410
lid_b       D1 505 543; E1 497 485 r; B 322 495; H 290 480
rduct_o     D1 318 530; E1 690 520 r; B 170 492; H 100 472
rduct_i     D1 488 530; E1 497 500 r; B 262 492; H 222 472
rduct_ol    D1 325 730; E1 670 738 r; B 160 655; H 122 650
rchin       E1 657 803 r; B 112 720; H 75 733; D1 210 785
rbot_f      D1 65 830; E1 965 832 r; S3 732 795
rlow_i      D1 517 683; B 318 620; H 290 607
rlow_i2     D1 515 765; B 285 710; H 232 700
dif_fin1    D1 685 690; B 485 628; H 470 612
fuel_c      E1 1090 205 r; E 468 368 r
"""
OUT = {}
if __name__ == "__main__":
    for line in MARKS.strip().splitlines():
        name, rest = line.split(None, 1)
        ms = []
        for t in rest.split(";"):
            c, x, y, *r = t.split()
            ms.append((CROP.get(c, c), x, y) if r else (CROP.get(c, c), x, y, "m"))
        if len(ms) > 1 and len({m[0][0] for m in ms}) > 1:
            v, miss = tri(ms)
            OUT[name] = v.round(4).tolist()
            print("%-10s (%.3f, %.3f, %.3f)" % (name, *v), "miss mm", miss)
    json.dump(OUT, open(os.path.join(HERE, "tri.json"), "w"), indent=0)
