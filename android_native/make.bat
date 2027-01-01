@echo off
rem ============================================================================
rem  make.bat - compilar Curso de Economia y sacar un APK firmado, sin salir de
rem  Windows. Gemelo del de aprendamos-juntos-japones.
rem
rem  Uso:  make.bat [objetivo]
rem
rem    release   (por omision) APK de release firmado, copiado a dist\
rem    debug     APK de debug, para iterar
rem    test      las pruebas JVM
rem    all       pruebas y luego release; lo que corres antes de repartir algo
rem    install   instala en el dispositivo/emulador conectado
rem    keystore  genera el keystore de firma y su keystore.properties
rem    clean     borra build\ y dist\
rem    help      esto
rem
rem  La firma sale de keystore.properties, que no se versiona. Sin ese archivo
rem  el release compila pero sale sin firmar y no se puede instalar; `make.bat
rem  keystore` lo crea.
rem ============================================================================
setlocal EnableExtensions
cd /d "%~dp0"

set "GRADLEW=%~dp0gradlew.bat"
set "KEYSTORE=keystore\economia-release.jks"
set "KEYALIAS=economia"
set "PROPS=keystore.properties"
set "APPID=com.aprendamosjuntos.economia"
set "APK=app\build\outputs\apk\release\app-release.apk"
set "APK_DEBUG=app\build\outputs\apk\debug\app-debug.apk"

set "TARGET=%~1"
if "%TARGET%"=="" set "TARGET=release"

if /i "%TARGET%"=="help"     goto :help
if /i "%TARGET%"=="-h"       goto :help
if /i "%TARGET%"=="/?"       goto :help
if /i "%TARGET%"=="debug"    goto :debug
if /i "%TARGET%"=="release"  goto :release
if /i "%TARGET%"=="test"     goto :test
if /i "%TARGET%"=="all"      goto :all
if /i "%TARGET%"=="install"  goto :install
if /i "%TARGET%"=="keystore" goto :keystore
if /i "%TARGET%"=="clean"    goto :clean

echo.
echo   No conozco el objetivo "%TARGET%".
call :help
exit /b 1

rem -- objetivos ---------------------------------------------------------------

:debug
call :banner "APK de debug"
call "%GRADLEW%" :app:assembleDebug
if errorlevel 1 goto :gradle_failed
call :report "%APK_DEBUG%"
goto :done

:test
call :banner "Pruebas"
call "%GRADLEW%" :app:testDebugUnitTest
if errorlevel 1 goto :tests_failed
echo   Todas en verde.
goto :done

:all
call :banner "Pruebas"
call "%GRADLEW%" :app:testDebugUnitTest
if errorlevel 1 goto :tests_failed
echo   Todas en verde.
goto :release

:release
if not exist "%PROPS%" goto :no_keystore
call :banner "APK de release firmado"
call "%GRADLEW%" :app:assembleRelease
if errorlevel 1 goto :gradle_failed
if not exist "%APK%" goto :no_apk

rem Copia con el nombre de la version, para no confundir dos APK en el escritorio.
call :read_version
if not exist dist mkdir dist
set "DIST=dist\economia-%VERSION%-release.apk"
copy /y "%APK%" "%DIST%" >nul
if errorlevel 1 (
  echo   No pude copiar el APK a dist\. Ahi lo tienes:
  set "DIST=%APK%"
)

call :verify "%DIST%"
call :report "%DIST%"
goto :done

:install
set "WHICH=%APK%"
if not exist "%WHICH%" set "WHICH=%APK_DEBUG%"
if not exist "%WHICH%" (
  echo   No hay ningun APK compilado todavia. Corre: make.bat release
  exit /b 1
)
call :find_sdk
set "ADB=%SDK%\platform-tools\adb.exe"
if not exist "%ADB%" (
  echo   No encontre adb en "%SDK%\platform-tools".
  echo   Define ANDROID_HOME apuntando a tu SDK de Android.
  exit /b 1
)
call :banner "Instalando %WHICH%"
"%ADB%" install -r "%WHICH%"
if errorlevel 1 (
  echo.
  echo   Fallo la instalacion.
  echo.
  echo   Si dice INSTALL_FAILED_UPDATE_INCOMPATIBLE, el telefono ya tiene
  echo   esta app firmada con otra llave. Debug y release no chocan entre
  echo   si: el debug se instala aparte, como .debug. Asi que casi seguro
  echo   es una instalacion vieja, anterior a esa separacion o firmada con
  echo   otro keystore. Android no deja cambiar de firma sin desinstalar,
  echo   y desinstalar borra el avance del alumno, asi que eso lo decides
  echo   tu:
  echo.
  echo       adb uninstall %APPID%
  echo       adb uninstall %APPID%.debug
  echo.
  echo   Con un dispositivo real, revisa tambien que este desbloqueado y
  echo   con la depuracion USB permitida.
  exit /b 1
)
goto :done

:clean
call :banner "Limpiando"
call "%GRADLEW%" clean
if exist dist rmdir /s /q dist
echo   Listo.
goto :done

rem -- generar el keystore -----------------------------------------------------

:keystore
if exist "%PROPS%" (
  echo.
  echo   Ya existe %PROPS%, y no lo voy a pisar: si el keystore que describe
  echo   firmo una version ya instalada, perderlo significa no poder volver a
  echo   actualizarla nunca.
  echo.
  echo   Si de verdad quieres uno nuevo, borra %PROPS% y %KEYSTORE% a mano.
  exit /b 1
)

call :find_keytool
if errorlevel 1 exit /b 1

call :banner "Keystore de firma"
echo   Se guardara en %KEYSTORE% y la contrasena en %PROPS%.
echo   Ninguno de los dos se versiona (ya estan en .gitignore).
echo.
echo   Usa letras y numeros: los simbolos ^& ^< ^> ^| ^^ %% se le atragantan a cmd
echo   al escribir el archivo.
echo.

rem ECONOMIA_KEYSTORE_PASSWORD evita las dos preguntas, para cuando esto corre
rem dentro de otro script: `Read-Host -AsSecureString` solo lee de la consola,
rem asi que sin esta salida el objetivo se queda colgado esperando a nadie.
if defined ECONOMIA_KEYSTORE_PASSWORD (
  echo   Tomando la contrasena de ECONOMIA_KEYSTORE_PASSWORD.
  set "PASSWORD=%ECONOMIA_KEYSTORE_PASSWORD%"
  set "PASS1=%ECONOMIA_KEYSTORE_PASSWORD%"
) else (
  call :ask_password "Contrasena para el keystore"
  rem `call set` porque dentro de este bloque %PASSWORD% se expandiria antes de
  rem que la pregunta lo haya llenado.
  call set "PASS1=%%PASSWORD%%"
  call :ask_password "Repitela"
)

if "%PASSWORD%"=="" (
  echo.
  echo   Una contrasena vacia no sirve para firmar. No genere nada.
  goto :keystore_abort
)
if not "%PASS1%"=="%PASSWORD%" (
  echo.
  echo   No coinciden. No genere nada.
  goto :keystore_abort
)

if not exist keystore mkdir keystore
rem La contrasena va en la linea de comando de keytool, asi que asoma un
rem instante en la lista de procesos. Es un keystore local de desarrollo; si
rem este fuera el de publicacion, generalo a mano en una maquina de confianza.
call "%KEYTOOL%" -genkeypair -noprompt -keystore "%KEYSTORE%" -alias "%KEYALIAS%" -keyalg RSA -keysize 2048 -validity 10000 -storepass "%PASSWORD%" -keypass "%PASSWORD%" -dname "CN=Curso de Economia, O=Aprendamos Juntos, L=MX, C=MX"
if errorlevel 1 (
  echo   keytool fallo. No escribi %PROPS%.
  goto :keystore_abort
)

> "%PROPS%" echo # Generado por make.bat keystore. No lo versiones.
>>"%PROPS%" echo storeFile=keystore/economia-release.jks
>>"%PROPS%" echo storePassword=%PASSWORD%
>>"%PROPS%" echo keyAlias=%KEYALIAS%
>>"%PROPS%" echo keyPassword=%PASSWORD%

set "PASS1="
set "PASSWORD="

echo.
echo   Hecho. Respalda %KEYSTORE% y su contrasena en algun lugar seguro:
echo   Android reconoce la app por su firma, y sin ese archivo no hay forma de
echo   publicar una actualizacion de esta misma app.
echo.
echo   Ahora ya puedes: make.bat release
goto :done

:keystore_abort
set "PASS1="
set "PASSWORD="
exit /b 1

rem -- ayudantes ---------------------------------------------------------------

:banner
echo.
echo ============================================================
echo   %~1
echo ============================================================
exit /b 0

:report
for %%F in ("%~1") do set "SIZE=%%~zF"
set /a "MB=%SIZE% / 1048576"
echo.
echo   %~1  (%MB% MB)
exit /b 0

rem Lee versionName de app\build.gradle.kts para nombrar el APK.
:read_version
set "VERSION=dev"
set "RAW="
for /f "tokens=2 delims==" %%v in ('findstr /r /c:"versionName *=" app\build.gradle.kts') do set "RAW=%%v"
if defined RAW set RAW=%RAW: =%
if defined RAW set RAW=%RAW:"=%
if defined RAW set "VERSION=%RAW%"
set "RAW="
exit /b 0

rem Comprueba que el APK quedo firmado de verdad, no solo que compilo.
:verify
set "BT="
call :find_sdk
if not exist "%SDK%\build-tools" exit /b 0
for /f "delims=" %%d in ('dir /b /ad /o-n "%SDK%\build-tools" 2^>nul') do if not defined BT set "BT=%%d"
if not defined BT exit /b 0
set "APKSIGNER=%SDK%\build-tools\%BT%\apksigner.bat"
if not exist "%APKSIGNER%" exit /b 0
call "%APKSIGNER%" verify "%~1" >nul 2>&1
if errorlevel 1 (
  echo.
  echo   AVISO: apksigner dice que este APK no quedo firmado. Revisa %PROPS%.
) else (
  echo.
  echo   Firma verificada con apksigner.
)
exit /b 0

rem SDK de Android: primero las variables de entorno, luego local.properties, al
rem final donde lo pone Android Studio por omision.
:find_sdk
set "SDK="
if defined ANDROID_HOME set "SDK=%ANDROID_HOME%"
if not defined SDK if defined ANDROID_SDK_ROOT set "SDK=%ANDROID_SDK_ROOT%"
if not defined SDK if exist local.properties for /f "tokens=1,* delims==" %%a in ('findstr /b "sdk.dir" local.properties') do set "SDK=%%b"
rem local.properties admite escapar las contrabarras y los dos puntos, asi que
rem la ruta puede llegar como C\:\\Users\\... y hay que deshacer las dos cosas.
rem `call set` da la segunda pasada de expansion que eso necesita.
if defined SDK call set "SDK=%%SDK:\\=\%%"
if defined SDK call set "SDK=%%SDK:\:=:%%"
if not defined SDK set "SDK=%LOCALAPPDATA%\Android\Sdk"
exit /b 0

rem keytool: el del PATH, el de JAVA_HOME, o el JDK que trae Android Studio.
:find_keytool
set "KEYTOOL="
for %%k in (keytool.exe) do if not defined KEYTOOL set "KEYTOOL=%%~$PATH:k"
if not defined KEYTOOL if defined JAVA_HOME if exist "%JAVA_HOME%\bin\keytool.exe" set "KEYTOOL=%JAVA_HOME%\bin\keytool.exe"
if not defined KEYTOOL if exist "%ProgramFiles%\Android\Android Studio\jbr\bin\keytool.exe" set "KEYTOOL=%ProgramFiles%\Android\Android Studio\jbr\bin\keytool.exe"
if not defined KEYTOOL (
  echo.
  echo   No encontre keytool. Viene con cualquier JDK; si tienes Android Studio
  echo   esta en su carpeta jbr\bin. Define JAVA_HOME y vuelve a intentar.
  exit /b 1
)
exit /b 0

rem Pregunta una contrasena sin mostrarla: `set /p` de cmd la escribiria en
rem pantalla y se quedaria en el buffer de la consola.
:ask_password
set "PASSWORD="
for /f "usebackq delims=" %%p in (`powershell -NoProfile -Command "$s = Read-Host -AsSecureString '%~1'; [Runtime.InteropServices.Marshal]::PtrToStringAuto([Runtime.InteropServices.Marshal]::SecureStringToBSTR($s))"`) do set "PASSWORD=%%p"
exit /b 0

rem -- salidas -----------------------------------------------------------------

:no_keystore
echo.
echo   Falta %PROPS%, asi que el APK saldria sin firmar y no se podria instalar
echo   en ningun telefono.
echo.
echo   Generalo con:   make.bat keystore
echo   O copialo de:   keystore.properties.example  (y rellenalo)
exit /b 1

:no_apk
echo.
echo   Gradle dijo que todo bien pero no aparecio %APK%.
exit /b 1

:gradle_failed
echo.
echo   La compilacion fallo. El error de Gradle esta arriba.
exit /b 1

:tests_failed
echo.
echo   Hay pruebas en rojo. El informe legible esta en:
echo   app\build\reports\tests\testDebugUnitTest\index.html
exit /b 1

:help
echo.
echo   make.bat [objetivo]
echo.
echo     release    APK de release firmado, copiado a dist\  (por omision)
echo     debug      APK de debug
echo     test       pruebas JVM
echo     all        pruebas y despues release
echo     install    instala en el dispositivo conectado
echo     keystore   genera el keystore de firma y keystore.properties
echo     clean      borra build\ y dist\
echo     help       esto
echo.
exit /b 0

:done
echo.
endlocal
exit /b 0
