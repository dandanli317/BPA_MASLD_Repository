@echo off
chcp 65001 >nul
REM ============================================================
REM  BPA-PPARG 复合物 GROMACS MD 运行脚本（Windows）
REM  流程：能量最小化 -> NVT -> NPT -> 50 ns 生产 MD
REM  使用全部 CPU 核心；如需调整核心数，改下面的 -nt 数值
REM ============================================================
setlocal
set GMX=%~dp0..\gromacs\bin\gmx.exe
set GMXLIB=%~dp0..\gromacs\share\gromacs\top
cd /d %~dp0

echo [1/4] 能量最小化 (EM) ...
"%GMX%" grompp -f em.mdp -c solv_ions.gro -p complex.top -o em.tpr -maxwarn 5
if errorlevel 1 goto :err
"%GMX%" mdrun -deffnm em -nt %NUMBER_OF_PROCESSORS%
if errorlevel 1 goto :err

echo [2/4] NVT 平衡 (100 ps) ...
"%GMX%" grompp -f nvt.mdp -c em.gro -r em.gro -p complex.top -o nvt.tpr -maxwarn 5
if errorlevel 1 goto :err
"%GMX%" mdrun -deffnm nvt -nt %NUMBER_OF_PROCESSORS%
if errorlevel 1 goto :err

echo [3/4] NPT 平衡 (100 ps) ...
"%GMX%" grompp -f npt.mdp -c nvt.gro -r nvt.gro -t nvt.cpt -p complex.top -o npt.tpr -maxwarn 5
if errorlevel 1 goto :err
"%GMX%" mdrun -deffnm npt -nt %NUMBER_OF_PROCESSORS%
if errorlevel 1 goto :err

echo [4/4] 生产 MD (50 ns) ...
"%GMX%" grompp -f md.mdp -c npt.gro -t npt.cpt -p complex.top -o md.tpr -maxwarn 5
if errorlevel 1 goto :err
"%GMX%" mdrun -deffnm md -nt %NUMBER_OF_PROCESSORS%
if errorlevel 1 goto :err

echo.
echo ============ 全部完成！============
echo 输出：md.xtc（轨迹） md.gro（末帧） md.edr（能量） md.log（日志）
echo ====================================
pause
exit /b 0

:err
echo.
echo [错误] 某一步失败，请查看上方日志。
pause
exit /b 1
