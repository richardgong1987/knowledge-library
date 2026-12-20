import unittest
from fractions import Fraction

from linear_algebra_lab import (ORDERS, PRICES, QUARTER_TURN, SCREEN, STRETCH, WEATHER,
                                add, determinant2, dot, inverse2, matrix_product,
                                matrix_vector, scale, stationary2)


class StoryNumbers(unittest.TestCase):
    def test_treasure_is_two_skips_and_a_step(self):
        self.assertEqual(add(scale(2, (1, 1)), (1, 0)), (3, 2))

    def test_perpendicular_arrows_have_zero_dot_product(self):
        self.assertEqual(dot((3, 2), (-2, 3)), 0)

    def test_screen_shows_the_swipe_as_a_combination_of_its_columns(self):
        self.assertEqual(matrix_vector(SCREEN, (3, 2)), (8, 1))
        self.assertEqual(add(scale(3, (2, 1)), scale(2, (1, -1))), (8, 1))

    def test_undo_machine_reverses_the_screen(self):
        self.assertEqual(determinant2(SCREEN), -3)
        undo = inverse2(SCREEN)
        self.assertEqual(undo, ((Fraction(1, 3), Fraction(1, 3)), (Fraction(1, 3), Fraction(-2, 3))))
        self.assertEqual(matrix_vector(undo, (8, 1)), (3, 2))

    def test_squashing_machine_has_no_inverse(self):
        with self.assertRaises(ValueError):
            inverse2(((1, 2), (2, 4)))

    def test_bakery_orders_cost_the_receipts(self):
        self.assertEqual(matrix_vector(ORDERS, PRICES), (10, 6, 8))
        self.assertEqual(matrix_vector(((2, 3), (1, 1)), PRICES[:2]), (7, 3))

    def test_rosas_receipt_adds_no_new_fact(self):
        john, ada, rosa = ORDERS
        self.assertEqual(tuple(3 * a - j for a, j in zip(ada, john)), rosa)
        self.assertEqual(matrix_vector(((0, 1, 1),), PRICES), (4,))  # Kit's receipt pins the prices

    def test_machine_order_matters(self):
        self.assertNotEqual(matrix_product(QUARTER_TURN, SCREEN), matrix_product(SCREEN, QUARTER_TURN))

    def test_stretch_mode_keeps_two_directions(self):
        self.assertEqual(matrix_vector(STRETCH, (1, 1)), (3, 3))
        self.assertEqual(matrix_vector(STRETCH, (1, -1)), (1, -1))

    def test_quarter_turn_keeps_length(self):
        turned = matrix_vector(QUARTER_TURN, (3, 2))
        self.assertEqual(turned, (-2, 3))
        self.assertEqual(dot(turned, turned), dot((3, 2), (3, 2)))

    def test_weather_settles_at_five_sevenths_rain(self):
        tomorrow = matrix_vector(WEATHER, (1, 0))
        self.assertEqual(tomorrow, (Fraction(4, 5), Fraction(1, 5)))
        self.assertEqual(matrix_vector(WEATHER, tomorrow), (Fraction(37, 50), Fraction(13, 50)))
        settled = stationary2(WEATHER)
        self.assertEqual(settled, (Fraction(5, 7), Fraction(2, 7)))
        self.assertEqual(matrix_vector(WEATHER, settled), settled)


if __name__ == "__main__":
    unittest.main()
