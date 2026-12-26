"""Tiles drawn for the sketches that the stages keep."""
import random
def mirror(rows): return [r.ljust(8)[:8] + r.ljust(8)[:8][::-1] for r in rows]
def tile(f): return [[1 if f(x, y) else 0 for x in range(16)] for y in range(16)]
def sparse(n, seed):
    r = random.Random(seed); pts = {(r.randrange(16), r.randrange(16)) for _ in range(n)}
    return tile(lambda x, y: (x, y) in pts)
def from_ascii(s): return [[c == "#" for c in r.ljust(16)[:16]] for r in (s.split("\n")[1:] + [""] * 16)[:16]]
def half(s): return [[c == "#" for c in r] for r in mirror((s.split("\n")[1:] + [""] * 16)[:16])]
FIR = half("""
       #
      ##
      #
     ##
    # ##
     ###
    ##
   ## ##
  #  ###
    ###
   ##  #
  ## ###
 #  ###
   ##  #
      ##
      ##""")
GRAVE = half("""

      ##
     #
    #  #
    # ##
    #  #
    #  #
    #
    #  #
    #
    # ##
    #
   #####
  # # #

""")
RUNE = from_ascii("""

    ########
   #        #
   #  #  #  #
   #  # ##  #
   #  ## #  #
   #  #  #  #
   #  #  #  #
   #  ####  #
   #  #  #  #
   #        #
   #        #
  ############
 # # # ## # # #
""")
SKULL = half("""


     ###
    #
   #  ##
   # ###
   #  ##
    #
     # #
     # #
      ##

  ##
    ##
  ##    """)
CANDLE = half("""


      #
      ##
      ##
       #

     ###
     #
     # #
     # #
     #
     ###
    ####

""")
