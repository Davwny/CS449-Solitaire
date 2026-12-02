
import unittest
from game import SolitaireGame


class TestSolitaireGame(unittest.TestCase):

    def test_new_game(self):
        """Test that a new game has an empty center."""
        game = SolitaireGame(7, "English")

        self.assertEqual(game.board[3][3], 0)
        self.assertEqual(game.board[3][2], 1)

    def test_valid_move(self):
        """Test a legal marble jump."""
        game = SolitaireGame(7, "English")

        result = game.make_move((3, 1), (3, 3))

        self.assertTrue(result)
        self.assertEqual(game.board[3][1], 0)
        self.assertEqual(game.board[3][2], 0)
        self.assertEqual(game.board[3][3], 1)

    def test_invalid_move(self):
        """Test that an invalid move is rejected."""
        game = SolitaireGame(7, "English")

        result = game.make_move((3, 2), (3, 3))

        self.assertFalse(result)
        self.assertEqual(game.board[3][3], 0)

    def test_game_not_over(self):
        """Test that a new game has legal moves."""
        game = SolitaireGame(7, "English")

        self.assertFalse(game.is_game_over())

    def test_game_over(self):
        """Test a board with no remaining moves."""
        game = SolitaireGame(7, "English")

        for row in range(game.size):
            for col in range(game.size):
                if game.board[row][col] != -1:
                    game.board[row][col] = 0

        game.board[3][3] = 1

        self.assertTrue(game.is_game_over())


    def test_english_board_shape(self):
        game = SolitaireGame(7, "English")

        playable = sum(
            cell != -1
            for row in game.board
            for cell in row
        )

        self.assertEqual(playable, 33)
        self.assertEqual(game.board[3][3], 0)
        self.assertEqual(game.board[0][0], -1)

    def test_diamond_board_shape(self):
        game = SolitaireGame(7, "Diamond")

        playable = sum(
            cell != -1
            for row in game.board
            for cell in row
        )

        self.assertEqual(playable, 25)
        self.assertEqual(game.board[3][3], 0)

    def test_hexagon_board_shape(self):
        game = SolitaireGame(7, "Hexagon")

        playable = sum(
            cell != -1
            for row in game.board
            for cell in row
        )

        self.assertEqual(playable, 37)
        self.assertEqual(game.board[3][3], 0)

    def test_all_board_sizes(self):
        for board_type in ("English", "Diamond", "Hexagon"):
            for size in (5, 7, 9):
                with self.subTest(
                    board_type=board_type,
                    size=size
                ):
                    game = SolitaireGame(size, board_type)

                    self.assertEqual(len(game.board), size)
                    self.assertTrue(
                        all(len(row) == size for row in game.board)
                    )
                    self.assertEqual(
                        game.board[size // 2][size // 2],
                        0
                    )

  
    def test_get_valid_moves(self):
        game = SolitaireGame(7, "English")

        moves = game.get_valid_moves()

        self.assertGreater(len(moves), 0)
        self.assertIn(((3, 1), (3, 3)), moves)

    def test_auto_move(self):
        game = SolitaireGame(7, "English")

        before = sum(row.count(1) for row in game.board)

        result = game.auto_move()

        after = sum(row.count(1) for row in game.board)

        self.assertTrue(result)
        self.assertEqual(after, before - 1)

    def test_randomize_board(self):
        game = SolitaireGame(7, "English")

        before = sum(row.count(1) for row in game.board)

        moves = game.randomize_board(3)

        after = sum(row.count(1) for row in game.board)

        self.assertEqual(moves, 3)
        self.assertEqual(after, before - 3)

    def test_record_and_replay(self):
        import tempfile
        import os

        game = SolitaireGame(7, "English")
        game.recording = True

        self.assertTrue(
            game.make_move((3, 1), (3, 3))
        )

        with tempfile.TemporaryDirectory() as folder:
            filename = os.path.join(folder, "test_recording.json")

            game.save_game(filename)

            replay = SolitaireGame()
            replay.load_game(filename)
            replay.replay_game()

            self.assertEqual(replay.board, game.board)
            self.assertEqual(
                len(replay.move_history), 1
            )
                  
    def test_complete_manual_record_and_replay(self):
        """Record and replay a complete manual game."""
        import tempfile
        import os

        game = SolitaireGame(7, "English")
        game.recording = True

        # Simulate manual moves until the game ends.
        while not game.is_game_over():
            moves = game.get_valid_moves()
            start, end = moves[0]

            self.assertTrue(game.make_move(start, end))

        self.assertTrue(game.is_game_over())
        self.assertGreater(len(game.move_history), 0)

        with tempfile.TemporaryDirectory() as folder:
            filename = os.path.join(folder, "manual.json")

            game.save_game(filename)

            replay = SolitaireGame()
            replay.load_game(filename)
            replay.replay_game()

            # Verify that the replay matches the original.
            self.assertEqual(replay.board, game.board)
            self.assertEqual(
                replay.move_history, game.move_history
            )
            self.assertTrue(replay.is_game_over())

    def test_randomized_manual_record_and_replay(self):
        """Record and replay a manual game with randomization."""
        import tempfile
        import os

        game = SolitaireGame(7, "English")
        game.recording = True

        manual_moves = 0
        randomized_moves = 0

        while not game.is_game_over():

            # Perform a manual move.
            moves = game.get_valid_moves()
            start, end = moves[0]

            self.assertTrue(game.make_move(start, end))
            manual_moves += 1

            # Randomize after every two manual moves.
            if manual_moves % 2 == 0:
                randomized_moves += game.randomize_board(3)

        self.assertTrue(game.is_game_over())
        self.assertGreater(manual_moves, 0)
        self.assertGreater(randomized_moves, 0)

        self.assertEqual(
            len(game.move_history),
            manual_moves + randomized_moves
        )

        with tempfile.TemporaryDirectory() as folder:
            filename = os.path.join(folder, "randomized.json")

            game.save_game(filename)

            replay = SolitaireGame()
            replay.load_game(filename)
            replay.replay_game()

            self.assertEqual(replay.board, game.board)
            self.assertEqual(
                replay.move_history, game.move_history
            )
            self.assertTrue(replay.is_game_over())           
    
    def test_complete_automated_record_and_replay(self):
        """Record and replay a complete automated game."""
        import tempfile
        import os

        game = SolitaireGame(7, "English")
        game.recording = True

        move_count = 0

        # Automatically play until no moves remain.
        while game.auto_move():
            move_count += 1

        self.assertTrue(game.is_game_over())
        self.assertGreater(move_count, 0)

        self.assertEqual(
            len(game.move_history), move_count
        )

        with tempfile.TemporaryDirectory() as folder:
            filename = os.path.join(folder, "automated.json")

            game.save_game(filename)

            replay = SolitaireGame()
            replay.load_game(filename)
            replay.replay_game()

            self.assertEqual(replay.board, game.board)
            self.assertEqual(
                replay.move_history, game.move_history
            )
            self.assertTrue(replay.is_game_over())
    
if __name__ == "__main__":
    unittest.main()