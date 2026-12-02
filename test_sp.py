import time
import main

# Standard initial board for checkers in this engine (32 squares)
# Rows 0-2: black pieces ('b'), Rows 5-7: white pieces ('w'), Rows 3-4: empty ('.')
board = ['.']*32
for s in range(12): board[s] = 'b'
for s in range(20, 32): board[s] = 'w'

print("Initial board length:", len(board))
col = 'b'
total_time = 0.0
moves_count = 0

start_wall = time.time()
for ply in range(40):
    moves = main.get_moves(board, col)
    if not moves:
        print(f"Game over at ply {ply}, no moves for {col}")
        break
    t0 = time.time()
    best_move = main.find_best_move(list(board), col)
    t1 = time.time()
    dt = t1 - t0
    total_time += dt
    moves_count += 1
    
    if best_move is None:
        print(f"No best move found at ply {ply}")
        break
    
    ch = main.apply_move(board, best_move, col)
    print(f"Ply {ply+1}: {col} played {main.m2s(best_move)} in {dt:.4f}s")
    col = 'w' if col == 'b' else 'b'

avg_time = total_time / max(1, moves_count)
print(f"Completed {moves_count} plies. Avg time per move: {avg_time:.4f}s")
