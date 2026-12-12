@echo off
if not exist build mkdir build
call "%ProgramFiles%\Microsoft Visual Studio\2022\Community\VC\Auxiliary\Build\vcvars64.bat" >nul
cl /nologo /std:c++20 /EHsc /O2 /fp:fast /LD /Fo:build\film.obj src\film.cpp /link /OUT:build\film.dll /IMPLIB:build\film.lib
