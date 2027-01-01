# Define NODES and EDGES here
NODES = {
    "Airport":     (0.0, 0.0),
    "ShahFaisal":  (2.5, 1.5),
    "Gulshan":     (5.0, 4.0),
    "Karsaz":      (5.5, 2.0),
    "TariqRoad":   (8.0, 2.0),
    "Saddar":      (10.5, 0.5),
    "Clifton":     (12.0, -1.5),
    "Nazimabad":   (8.5, 6.0),
}
EDGES =[
   ("Airport", "ShahFaisal", 3.2, 50),
    ("Airport", "Karsaz",     6.5, 60),
    ("ShahFaisal", "Karsaz",  3.8, 45),
    ("ShahFaisal", "Gulshan", 4.5, 40),
    ("Karsaz", "Gulshan",     2.5, 45),
    ("Karsaz", "TariqRoad",   3.0, 50),
    ("Gulshan", "Nazimabad",  4.2, 40),
    ("Gulshan", "TariqRoad",  3.6, 35),
    ("Nazimabad", "Saddar",   6.8, 40),
    ("TariqRoad", "Saddar",   3.5, 45),
    ("TariqRoad", "Clifton",  5.5, 50),
    ("Saddar", "Clifton",     3.2, 40),

]