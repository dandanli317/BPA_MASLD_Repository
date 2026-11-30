@echo off
chcp 65001 >nul
REM ============================================================
REM  BPA-PPARG MD 轨迹分析脚本（GROMACS，Windows）
REM  在 MD 跑完后运行，生成 RMSD/RMSF/Rg/氢键/最小距离等 .xvg
REM  注意：BPA 组已在 .tpr 中内置（组 13），无需 make_ndx
REM ============================================================
setlocal
set GMX=%~dp0..\gromacs\bin\gmx.exe
set GMXLIB=%~dp0..\gromacs\share\gromacs\top
cd /d %~dp0

if not exist md.tpr (
    echo [错误] 未找到 md.tpr，请先运行 run_md.bat 完成 MD。
    pause
    exit /b 1
)

echo [1/6] 蛋白骨架 RMSD ...
(echo Backbone & echo Backbone) | "%GMX%" rms -s md.tpr -f md.xtc -o rmsd_bb.xvg -tu ns >nul 2>&1

echo [2/6] 配体 BPA RMSD ...
(echo BPA & echo BPA) | "%GMX%" rms -s md.tpr -f md.xtc -o rmsd_lig.xvg -tu ns >nul 2>&1

echo [3/6] 蛋白 Cα RMSF ...
echo C-alpha | "%GMX%" rmsf -s md.tpr -f md.xtc -o rmsf.xvg -res >nul 2>&1

echo [4/6] 回转半径 Rg ...
echo Protein | "%GMX%" gyrate -s md.tpr -f md.xtc -o rg.xvg >nul 2>&1

echo [5/6] 氢键（蛋白-BPA）...
(echo Protein & echo BPA) | "%GMX%" hbond -s md.tpr -f md.xtc -num hbond.xvg >nul 2>&1

echo [6/6] 最小距离（蛋白-BPA）...
(echo Protein & echo BPA) | "%GMX%" mindist -s md.tpr -f md.xtc -od mindist.xvg >nul 2>&1

echo.
echo ============ 分析完成！============
echo 生成文件：
echo   rmsd_bb.xvg   蛋白骨架 RMSD
echo   rmsd_lig.xvg  配体 RMSD
echo   rmsf.xvg      蛋白逐残基 RMSF
echo   rg.xvg        回转半径
echo   hbond.xvg     蛋白-配体氢键数
echo   mindist.xvg   蛋白-配体最小距离
echo ====================================
echo 把这些 .xvg 文件拷回本机，用 plot_md.py 出图。
pause
