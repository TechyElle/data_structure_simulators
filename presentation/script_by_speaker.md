# DSA Video Presentation — Script by Speaker

Use this file to record your own voice lines. Members are listed alphabetically by surname.

## Pronunciation & Wording Notes

- **`customtkinter`**: Say **"Custom T-K-inter"** (or "Custom Tkinter").
- **`PegStack`**: Say **"Peg Stack"** (two clear words).
- **`LIFO`**: Say **"LIE-foh"** (or spell out "L-I-F-O") — Last In, First Out.
- **`FIFO`**: Say **"FY-foh"** (or spell out "F-I-F-O") — First In, First Out.
- **`BFS`**: Say **"B-F-S"** — Breadth-First Search.
- **Formulas**: Say **"two to the power n, minus one"** (never read symbols literally).

---

## 1. Emmanuel Aguilar (Total: 2:05 | 257 words)

### Segment 3: Case 2 — Parking Lot (Queue, FIFO) | 02:50 – 04:55 (2:05 | 257 words)
*Clip: `demo/parking_lot_queue_demo.mp4` | Output file: `presentation/audio/aguilar_seg3.wav`*

> Thanks, Cielle! Now let's look at Case Study 2: the same ten-slot Parking Lot, but implemented as a **Queue**, which follows the **FIFO** rule—First In, First Out.
>
> Unlike a stack, a queue has a **front** and a **rear**, just like a drive-thru lane. The first car to enter is the first car in line to leave.
>
> On screen, we start by entering Cars 1, 2, and 3, then click **Fill Lot** to fill all ten slots. Trying to enter another car while full is blocked.
>
> Now we select **Car 4** and click **Depart Selected**. Because Cars 1, 2, and 3 are ahead of Car 4 at the front, they dequeue from the lot into the temporary **street** holding queue. Once Car 4 departs permanently, Cars 6 through 10 behind it shift forward to Slots 1 through 5, and Cars 1, 2, and 3 re-enter at the **rear** in Slots 6, 7, and 8.
>
> Next, we set the speed slider to 2.0x and select **Car 5**, which is now at the front. Since nothing is blocking the front exit, Car 5 departs directly without any other car having to move to the street.
>
> Finally, we click **Enter Car**, and **Car 11** joins at the rear in Slot 9. Comparing Case 1 and Case 2 shows how switching from a LIFO Stack to a FIFO Queue completely changes how cars move. Next up is Marisol with Binary Trees!

---

## 2. Marisol B. Dubpaleg (Total: 2:45 | 345 words)

### Segment 4: Case 3 — Binary Tree Traversal | 04:55 – 06:50 (1:55 | 240 words)
*Clip: `demo/binary_tree_traversal_demo.mp4` + `tree_explainer.png` | Output file: `presentation/audio/dubpaleg_seg4.wav`*

> Thank you, Emmanuel! Moving on to Case Study 3, we have the **Binary Tree Traversal** simulator.
>
> A binary tree is a hierarchy where each node can have at most two children: a left child and a right child. Our simulator supports up to depth 4 and 15 nodes, with four presets: Balanced 7, Full 15, Left-Heavy, and Right-Heavy.
>
> In the demo clip, you can see the Balanced 7 tree running **Preorder** at 1.5x speed—lighting up visited nodes in green and the active node in gold—before switching to **Level-Order** at 2.5x, **Postorder** on the Full 15 tree at 4.0x, and **Inorder** on the Left-Heavy tree where node 99 is added.
>
> Now look at the explainer card to see all four traversal rules clearly on the same seven-node tree, A through G:
> - **Preorder** visits Root, Left, then Right: A, B, D, E, C, F, G.
> - **Inorder** visits Left, Root, then Right: D, B, E, A, F, C, G.
> - **Postorder** visits Left, Right, then Root: D, E, B, F, G, C, A.
> - **Level-Order**, or Breadth-First Search, uses a queue to visit nodes level by level from top to bottom: A, B, C, D, E, F, G.
>
> Watching both the live step log and these four sequences side by side makes it easy to compare depth-first and breadth-first traversal. Over to Cristian for Case Study 4!

### Segment 7: Architecture & Data Separation | 10:50 – 11:40 (0:50 | 105 words)
*Visual: `presentation/_cards/arch_explainer.png` | Output file: `presentation/audio/dubpaleg_seg7.wav`*

> Thanks, Jayson! Shifting from Towers of Hanoi to how we structured the code, every simulator in our project is split into **two files**:
>
> On the left is the **Data Holder** file—such as the parking lot data file or the Hanoi data file. It stores only constants, color palettes, and dataclass state objects, with zero business logic.
>
> On the right is the **Execution Engine** file, which imports the Data Holder and runs the actual data structure operations, animations, and user interface.
>
> We also use a type-checking guard for type hints so the two files never create circular imports at runtime. Over to Jayson for code quality!

---

## 3. Jayson Cris Mamaril (Total: 2:50 | 347 words)

### Segment 6: Case 5 — Towers of Hanoi | 08:50 – 10:50 (2:00 | 247 words)
*Clip: `demo/towers_of_hanoi_demo.mp4` | Output file: `presentation/audio/mamaril_seg6.wav`*

> Thank you, Cristian! Case Study 5 is **Towers of Hanoi**, a classic recursive puzzle built with three **PegStack** stacks: Peg A as Source, Peg B as Auxiliary, and Peg C as Destination.
>
> Our simulator supports **3 to 8 disks**. The goal is to move all disks from Peg A to Peg C following two rules: move only **one top disk** at a time, and **never place a larger disk on top of a smaller disk**.
>
> In the demo, we start with 4 disks and make three manual moves at 1.5x speed. Then we intentionally try an illegal move from Peg A to Peg B, placing a larger disk onto a smaller one—and the simulator blocks it cleanly.
>
> Next, we click **Step Move** three times to see optimal single moves, and **Undo** twice to reverse them while updating the Live Move Log.
>
> Then we reset, switch to **5 disks**, and raise the speed to 2.0x. Notice the optimal move counter: the minimum number of moves is **two to the power n, minus one**. For 4 disks, that is 15 moves; for 5 disks, 31 moves.
>
> We click **Auto Solve**, **Pause** mid-way to inspect the pegs, and resume until all five disks stack on Peg C—solved in 31 moves! Now Marisol will walk us through our code architecture.

### Segment 8: Code Quality & Self-Test | 11:40 – 12:30 (0:50 | 100 words)
*Visual: `presentation/_cards/quality_explainer.png` | Output file: `presentation/audio/mamaril_seg8.wav`*

> Thanks, Marisol! Alongside clean file separation, we followed strict defensive programming standards.
>
> Every functional boundary in our engines is wrapped in try-except blocks—catching specific errors like overflow or value errors first—so the app never crashes with a raw traceback.
>
> We also followed consistent snake-case naming, 79-character code lines, 72-character comment lines, and plain-spoken comments.
>
> Most importantly, every simulator includes a headless **self-test flag**, shown on the card. Running it verifies all core data structure operations without opening a window and prints that all self-test assertions passed. Now Cristian will close us out!

---

## 4. Cielle Mae Peñamora (Total: 2:50 | 353 words)

### Segment 1: Intro & Project Overview | 00:00 – 00:55 (0:55 | 116 words)
*Visual: `presentation/_cards/title_card.png` | Output file: `presentation/audio/penamora_seg1.wav`*

> Good day, everyone! We are BSCpE students from the Polytechnic University of the Philippines, and today we are presenting our Data Structures and Algorithms project: Data Structure Simulators.
>
> Instead of only printing text in a terminal, we built five interactive visual simulators using Python and CustomTkinter. Watching data structures move in real time makes it much easier to see how their rules work.
>
> Our project covers five classic case studies: a Stack-based Parking Lot, a Queue-based Parking Lot, Binary Tree Traversal, a Binary Search Tree, and Towers of Hanoi.
>
> Every simulator follows the same clean two-file architecture and includes a built-in headless self-test. Let's jump right into Case Study 1!

### Segment 2: Case 1 — Parking Lot (Stack, LIFO) | 00:55 – 02:50 (1:55 | 237 words)
*Clip: `demo/parking_lot_stack_demo.mp4` | Output file: `presentation/audio/penamora_seg2.wav`*

> For Case Study 1, we have the Parking Lot Simulator using a **Stack**, which follows the **LIFO** rule—Last In, First Out.
>
> Think of a dead-end, ten-slot parking lot with only one opening for both entrance and exit. Because there is only one way out, the last car that parks is always the first car that can leave.
>
> On screen, Cars 1, 2, and 3 enter one by one using `push` onto the lot stack. Next, clicking **Fill Lot** fills all ten slots. When we try to add another car, the simulator blocks it because the lot is full at 10 out of 10.
>
> Now watch as we click **Car 5** on the canvas and hit **Depart Selected**. Car 5 is blocked by Cars 6 through 10. So one by one, those blocking cars pop out of the lot and push onto the temporary **street** holding stack. Once Car 5 leaves, the blockers pop back from the street and push into the lot in reverse order.
>
> On the right, the Live Movement Log records every entry and exit, including blockers that step out and re-enter.
>
> Next, we raise the speed to 2.0x and pick **Car 1**—the bottom car—from the dropdown. All nine cars above it move to the street, Car 1 departs, and the nine cars return. Finally, **Car 11** parks in Slot 9. Over to you, Emmanuel!

---

## 5. Cristian Talidong (Total: 2:35 | 314 words)

### Segment 5: Case 4 — Binary Search Tree | 06:50 – 08:50 (2:00 | 246 words)
*Clip: `demo/binary_search_tree_demo.mp4` | Output file: `presentation/audio/talidong_seg5.wav`*

> Thanks, Marisol! For Case Study 4, we built a **Binary Search Tree**, or **BST**, simulator.
>
> A BST is a binary tree with a strict ordering rule: for every node, smaller values go to the **left** child, and larger values go to the **right** child. In our implementation, **duplicate values also go to the right**, so equal numbers are kept without breaking the search order.
>
> On screen, we type comma-separated numbers—`50, 70, 60, 30, 40, 20, 80`—and click **Generate** to build the tree on the dark canvas. Notice the traversal bar at the top, which shows the current Preorder sequence as the tree updates.
>
> Next, we type `90` and `10` in the Value box and click **Insert** to place them into the tree one by one.
>
> Because of the BST ordering rule, **Search** is fast: at each node, we compare the target and go left or right. When we search for `90`, the simulator highlights node 90 in white right on the canvas.
>
> Finally, we test **Delete** on `90` and `10`, and click **Reset**. Our delete logic handles all three cases: removing a leaf node directly, replacing a one-child node with its child, and for a two-child node, replacing it with its **inorder successor**—the smallest value in its right subtree. Over to Jayson for Case Study 5!

### Segment 9: Team Summary & Closing | 12:30 – 13:05 (0:35 | 68 words)
*Visual: `presentation/_cards/closing_card.png` | Output file: `presentation/audio/talidong_seg9.wav`*

> Thank you, Jayson! Building these five simulators—Stack, Queue, Binary Tree Traversal, Binary Search Tree, and Towers of Hanoi—helped us connect DSA theory directly to visual behavior and clean software engineering.
>
> On behalf of Emmanuel Aguilar, Marisol B. Dubpaleg, Jayson Cris Mamaril, Cielle Mae Peñamora, and myself, Cristian Talidong—thank you for watching our presentation!
