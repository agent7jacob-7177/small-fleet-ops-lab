# order
`plan(tasks)` puts tasks in running order. `tasks` is a dict: name -> list of names it needs first. Names that are only mentioned as a need are tasks as well, without needs of their own.
It returns a list of stages (lists of names). Each task is in the earliest stage in which all its needs are in earlier stages. Names inside a stage are sorted.
A need listed twice counts once. The input is never changed.
If tasks depend on each other in a circle, `Circle` (a ValueError) is raised. Its `path` attribute is the circle, starting and ending with its alphabetically smallest name, each task followed by one it needs: for a needs b, b needs a, the path is ["a", "b", "a"]. Tasks that only lead to a circle are not in the path. When there are several circles, report the shortest one; of equally short ones the one whose path comes first alphabetically.
