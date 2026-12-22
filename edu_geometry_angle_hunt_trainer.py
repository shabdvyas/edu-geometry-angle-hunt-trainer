"""Geometry Angle Hunt Trainer - classify angles and hunt missing ones."""
import math
import random


def classify(degrees):
    degrees = degrees % 360
    if degrees == 0:
        return "zero angle"
    if degrees < 90:
        return "acute"
    if degrees == 90:
        return "right angle"
    if degrees < 180:
        return "obtuse"
    if degrees == 180:
        return "straight angle"
    return "reflex"


def complement(degrees):
    if not 0 < degrees < 90:
        raise ValueError("only acute angles have complements")
    return 90 - degrees


def supplement(degrees):
    if not 0 < degrees < 180:
        raise ValueError("supplement needs an angle between 0 and 180")
    return 180 - degrees


def angle_between_points(a, vertex, b):
    """Angle AVB in degrees from coordinates."""
    v1 = (a[0] - vertex[0], a[1] - vertex[1])
    v2 = (b[0] - vertex[0], b[1] - vertex[1])
    dot = v1[0] * v2[0] + v1[1] * v2[1]
    mag = math.hypot(*v1) * math.hypot(*v2)
    if mag == 0:
        raise ValueError("points must differ from the vertex")
    return round(math.degrees(math.acos(max(-1.0, min(1.0, dot / mag)))), 2)


def triangle_missing(angle_a, angle_b):
    third = 180 - angle_a - angle_b
    if third <= 0:
        raise ValueError("those angles cannot form a triangle")
    return third


def triangle_kind(sides):
    a, b, c = sorted(sides)
    if a + b <= c:
        return "not a triangle"
    if a == b == c:
        return "equilateral"
    shape = "isosceles" if a == b or b == c else "scalene"
    if abs(a * a + b * b - c * c) < 1e-9:
        return shape + ", right-angled"
    if a * a + b * b > c * c:
        return shape + ", acute"
    return shape + ", obtuse"


def polygon_interior_sum(sides):
    if sides < 3:
        raise ValueError("a polygon needs at least 3 sides")
    return (sides - 2) * 180


def regular_polygon_angles(sides):
    interior = polygon_interior_sum(sides) / sides
    return interior, 180 - interior  # interior, exterior


def parallel_line_angles(angle):
    """All eight angles formed by a transversal cutting parallel lines."""
    return {
        "given": angle,
        "vertically_opposite": angle,
        "corresponding": angle,
        "alternate_interior": angle,
        "co_interior_supplement": 180 - angle,
        "adjacent_on_straight_line": 180 - angle,
    }


def around_a_point(known_angles):
    missing = 360 - sum(known_angles)
    if missing <= 0:
        raise ValueError("known angles already fill or exceed 360 degrees")
    return missing


def make_hunt(count=6, seed=9):
    rng = random.Random(seed)
    hunt = []
    for _ in range(count):
        kind = rng.choice(["complement", "supplement", "triangle", "polygon"])
        if kind == "complement":
            a = rng.randint(11, 89)
            hunt.append((f"Complement of {a} degrees?", complement(a)))
        elif kind == "supplement":
            a = rng.randint(15, 165)
            hunt.append((f"Supplement of {a} degrees?", supplement(a)))
        elif kind == "triangle":
            a, b = rng.randint(30, 80), rng.randint(30, 80)
            hunt.append((f"Triangle angles {a} and {b} degrees - third angle?",
                         triangle_missing(a, b)))
        else:
            sides = rng.choice([5, 6, 8, 9, 10, 12])
            hunt.append((f"Interior angle of a regular {sides}-gon?",
                         regular_polygon_angles(sides)[0]))
    return hunt


def grade(hunt, answers, tolerance=0.01):
    results = [(q, given, expected, abs(given - expected) <= tolerance)
               for (q, expected), given in zip(hunt, answers)]
    return sum(1 for *_, ok in results if ok), results


def demo():
    for degrees in [35, 90, 128, 180, 270, 359]:
        print(f"{degrees:>3} degrees: {classify(degrees)}")
    print("\nAngle at origin between (1,0) and (1,1):",
          angle_between_points((1, 0), (0, 0), (1, 1)), "degrees")
    print("Triangle 55 + 65 -> third:", triangle_missing(55, 65))
    for sides in [(3, 4, 5), (5, 5, 5), (4, 4, 6), (2, 3, 9)]:
        print(f"Sides {sides}: {triangle_kind(sides)}")
    for sides in [5, 6, 8]:
        interior, exterior = regular_polygon_angles(sides)
        print(f"Regular {sides}-gon: interior {interior:g}, exterior {exterior:g}, "
              f"sum {polygon_interior_sum(sides)}")
    print("Parallel lines, transversal angle 68:", parallel_line_angles(68))
    print("Around a point, known [90, 120, 80] -> missing:",
          around_a_point([90, 120, 80]))
    hunt = make_hunt()
    simulated = [answer if i != 0 else answer + 10 for i, (_, answer) in enumerate(hunt)]
    score, results = grade(hunt, simulated)
    print("\nAngle hunt (simulated learner):")
    for question, given, expected, ok in results:
        print(f"  {'OK ' if ok else 'MISS'} {question} gave {given}, answer {expected:g}")
    print(f"Score: {score}/{len(hunt)}")


if __name__ == "__main__":
    demo()
