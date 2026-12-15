"""Beat 7 (22.59-26.36 s): DAY 365. Wider shot: a whole year has passed.
LEFT: warmth 2. The green chart climbs; the grateful owner bows twice to his team and a customer, who clap over their
heads; hearts rise; he ends upright, hand on his heart.
RIGHT: the red chart falls; the coins are gone; he feels the empty counter; the lamp flickers, he looks up, it goes out
(room goes dark); he slumps and sinks to the floor, hugging his knees."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import sets as Z
import kit_q4 as K
S = Z.S

def build():
    sc = S.Scene(Z.DUR)
    K.left7(sc.L)
    K.right7(sc.R)
    return sc
