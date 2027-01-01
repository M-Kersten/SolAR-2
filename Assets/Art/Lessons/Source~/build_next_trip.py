"""Prints the photo for the page after the end of the game. Run it from this folder:
   python3 build_next_trip.py
It writes ../NextTrip/NextTrip_Tea.png. There are no words in it, so it is the same in every language. The photo comes from the game
itself: Sputnik at the mug of water on Mars, where the next trip begins."""
import os

from ink_kit import HERE, Print

p = Print(157)
p.photo(os.path.join(HERE, "NextTrip_Tea.jpg"))
p.save(os.path.join(HERE, "..", "NextTrip", "NextTrip_Tea.png"))
