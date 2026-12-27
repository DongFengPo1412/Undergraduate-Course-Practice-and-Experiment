# C Programming Labs / C语言实验

Course assignments and source examples archived by Chaoran Liu (刘超然). The current layout contains separate lab programs, two struct exercises and a course project, rather than one consolidated source file.

## Actual source files

Use Visual Studio with the v143 C++ tools and Windows SDK. Each maintained Lab01–Lab04 exercise has its own `main`. The separate `Project1` solution (`C语言.sln`) preserves a collection of source examples. Its `main` functions are commented out, so it has no executable entry point. The Lab01 solution defaults to guessing a number (1-3), and Lab02 defaults to matrix transposition (2-2). To select another exercise, set `LabEntry` to its final digit (1–3 for Lab01, 1–2 for Lab02). Run this example in the Lab01 directory from a Visual Studio Developer Command Prompt.

```bat
msbuild "实验-Lab-实验1.sln" /p:Configuration=Debug /p:Platform=x64 /p:LabEntry=1
```

The selected executable goes into `x64/Debug/lab1/` for this example. Labs 03 and 04 each build a single program.

| File | Archive location |
| --- | --- |
| `实验-Lab-实验1-1.c` | [Labs-课内实验/Lab01-实验01/实验-Lab-实验1-1.c](Labs-%E8%AF%BE%E5%86%85%E5%AE%9E%E9%AA%8C/Lab01-%E5%AE%9E%E9%AA%8C01/%E5%AE%9E%E9%AA%8C-Lab-%E5%AE%9E%E9%AA%8C1-1.c) |
| `实验-Lab-实验1-2.c` | [Labs-课内实验/Lab01-实验01/实验-Lab-实验1-2.c](Labs-%E8%AF%BE%E5%86%85%E5%AE%9E%E9%AA%8C/Lab01-%E5%AE%9E%E9%AA%8C01/%E5%AE%9E%E9%AA%8C-Lab-%E5%AE%9E%E9%AA%8C1-2.c) |
| `实验-Lab-实验1-3.c` | [Labs-课内实验/Lab01-实验01/实验-Lab-实验1-3.c](Labs-%E8%AF%BE%E5%86%85%E5%AE%9E%E9%AA%8C/Lab01-%E5%AE%9E%E9%AA%8C01/%E5%AE%9E%E9%AA%8C-Lab-%E5%AE%9E%E9%AA%8C1-3.c) |
| `实验-Lab-实验2-1.c` | [Labs-课内实验/Lab02-实验02/实验-Lab-实验2-1.c](Labs-%E8%AF%BE%E5%86%85%E5%AE%9E%E9%AA%8C/Lab02-%E5%AE%9E%E9%AA%8C02/%E5%AE%9E%E9%AA%8C-Lab-%E5%AE%9E%E9%AA%8C2-1.c) |
| `实验-Lab-实验2-2.c` | [Labs-课内实验/Lab02-实验02/实验-Lab-实验2-2.c](Labs-%E8%AF%BE%E5%86%85%E5%AE%9E%E9%AA%8C/Lab02-%E5%AE%9E%E9%AA%8C02/%E5%AE%9E%E9%AA%8C-Lab-%E5%AE%9E%E9%AA%8C2-2.c) |
| `实验-Lab-实验3.c` | [Labs-课内实验/Lab03-实验03/实验-Lab-实验3.c](Labs-%E8%AF%BE%E5%86%85%E5%AE%9E%E9%AA%8C/Lab03-%E5%AE%9E%E9%AA%8C03/%E5%AE%9E%E9%AA%8C-Lab-%E5%AE%9E%E9%AA%8C3.c) |
| `实验-Lab-实验4.c` | [Labs-课内实验/Lab04-实验04/实验-Lab-实验4.c](Labs-%E8%AF%BE%E5%86%85%E5%AE%9E%E9%AA%8C/Lab04-%E5%AE%9E%E9%AA%8C04/%E5%AE%9E%E9%AA%8C-Lab-%E5%AE%9E%E9%AA%8C4.c) |
| `C语言课程.c` | [Project1-期末大作业工程/C语言课程.c](Project1-%E6%9C%9F%E6%9C%AB%E5%A4%A7%E4%BD%9C%E4%B8%9A%E5%B7%A5%E7%A8%8B/C%E8%AF%AD%E8%A8%80%E8%AF%BE%E7%A8%8B.c) |
| `ch10_Scores_Management.c` | [Source-核心源码/ch10_Scores_Management.c](Source-%E6%A0%B8%E5%BF%83%E6%BA%90%E7%A0%81/ch10_Scores_Management.c) |
| `ch9_Structs_Average.c` | [Source-核心源码/ch9_Structs_Average.c](Source-%E6%A0%B8%E5%BF%83%E6%BA%90%E7%A0%81/ch9_Structs_Average.c) |

## Reports

- [Lab_Report_1_Basic_Structures.pdf](Docs-%E8%AF%BE%E4%BB%B6%E4%B8%8E%E6%96%87%E6%A1%A3-docs/Lab_Report_1_Basic_Structures.pdf)
- [Lab_Report_2_Arrays.pdf](Docs-%E8%AF%BE%E4%BB%B6%E4%B8%8E%E6%96%87%E6%A1%A3-docs/Lab_Report_2_Arrays.pdf)
- [Lab_Report_3_Functions.pdf](Docs-%E8%AF%BE%E4%BB%B6%E4%B8%8E%E6%96%87%E6%A1%A3-docs/Lab_Report_3_Functions.pdf)
- [Lab_Report_4_Structures.pdf](Docs-%E8%AF%BE%E4%BB%B6%E4%B8%8E%E6%96%87%E6%A1%A3-docs/Lab_Report_4_Structures.pdf)

## Version and reproduction boundaries

The source table includes the historical Project1 listing for reference. The reports, Visual Studio caches and historical binaries reflect earlier course work. Build the selected source to run the maintained version.
