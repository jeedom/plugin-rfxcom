Complemento para usar una clave RFXcom con Jeedom. Este complemento
funciona tanto local como remotamente (con el complemento Jeedom
Link)

El complemento RFXcom le permite comunicarse con todos los periféricos.
compatible con el módulo USB RFXCOM. Entre estos dispositivos están
encuentra las siguientes marcas : Oregón, LaCross, Chacon, X10, DI-O,
Blyss, etc..

Configuración del plugin
=======================

Después de instalar el complemento, solo necesita activarlo y poner
puerto en auto, después de guardar el demonio debería iniciarse. El complemento
ya está configurado por defecto; no tienes que hacer nada más.
Sin embargo, puede modificar esta configuración. Aquí está el detalle de
Configuraciones :

-   **Dependencias** : esta parte le da el estado de las dependencias,
    si no están bien, puede iniciarlos a mano o
    espera 5 min, Jeedom los lanzará solo.

-   **Demonio** : esta parte te da el estado del demonio, si no es
    no está bien, puede iniciarlo a mano o esperar 5 minutos,
    Jeedom lo lanzará solo.

-   **Configuration** : esta parte le permite configurar los parámetros
    plugin general.

    -   *Prohibir las siguientes identificaciones* : permite dar una lista
        de identificadores RFXcom a Jeedom para que no cree
        equipo correspondiente. Los identificadores deben ser
        separados por espacios. Ejemplo : "1356AD87 DB54AF".

-   **Demonio** : ajustes de configuración de daemon.

    -   *Puerto RFXcom* : el puerto USB en el cual su interfaz RFXcom
        está conectado.

        > **Tip**
        >
        > Si no sabe qué puerto USB se utiliza, puede
        > simplemente indique "Auto". Pero cuidado con algunos módulos
        > puede entrar en conflicto con el descubrimiento automático
        > (tipo teleinfo) y la selección automática no funcionará.

    -   *Velocidad de comunicación* : velocidad de comunicación de
        Puerto RFXcom.

        > **Tip**
        >
        > Dejar por defecto a menos que use uno antiguo
        > modelo de controlador.

    -   \_Puerto de zócalo interno (modificación peligrosa : permite
        modificar el puerto de comunicación interna del demonio.

        > **Important**
        >
        > Cambie solo si sabe lo que está haciendo.

-   *Protocoles* : permite seleccionar los protocolos activos de
    la interfaz RFXcom.

    > **Important**
    >
    > No los active a todos, algunos son incompatibles entre sí, aquí está
    > la matriz de compatibilidad :

Para iniciar el demonio en depuración es suficiente en el nivel de configuración
registros de complementos para depurar, guardar y relanzar el
Demonio.

> **Important**
>
> En este modo, el demonio es muy hablador.. Una vez que finaliza la depuración, se
> no olvides hacer clic en "Reiniciar" para salir del modo
> Depurar !!

Configuración del equipo
=============================

Se puede acceder a la configuración del equipo RFXcom desde el menú
plugins luego protocolo de automatización del hogar. Lo encuentras aqui :

-   un botón para crear equipos manualmente

-   un botón para cambiar al modo de inclusión

-   un botón para mostrar la configuración del complemento

-   un botón que le da el estado de salud de todo su equipo
    RFXcom

-   finalmente a continuación encontrará la lista de su equipo

Al hacer clic en uno de sus equipos, llega a la página
configuración de su equipo que incluye 2 pestañas, equipo y
commandes.

-   **Pestaña del equipo** :

-   **Nombre del dispositivo RFXcom** : nombre de su equipo RFXcom

-   **ID** : la identificación de su sonda (se debe cambiar solo con conocimiento
    causa)

-   **Activer** : activa su equipo

-   **Visible** : lo hace visible en el tablero

-   **Objeto padre** : indica el objeto padre al que pertenece
    equipo

-   **Categoría** : categorías de equipos (puede pertenecer a
    categorías múltiples)

-   **No comprobar la batería** : dile a Jeedom que no te diga
    alerta si el equipo envía un marco de batería baja
    (algunos módulos no manejan esta información correctamente y generan
    alertas falsas)

-   **Tiempo máximo permitido entre 2 mensajes (min)** : el retraso máximo
    permitido entre 2 mensajes antes de que Jeedom declare el equipo
    en tiempo de espera".

-   **Recuperar Identificación (cambio de batería)** : el RFXcom tiene la particularidad
    cambiar la Identificación de la sonda al cambiar la batería, Jeedom
    ofrece un asistente para facilitar la operación. Usted debe :

    -   cambie la batería de su sonda

    -   espera a que se cree Jeedom y ve a la nueva sonda
        creado

    -   presione el botón "Recuperar Identificación (cambiar batería)"

    -   En la ventana, en el menú desplegable, elija la sonda anterior,

    -   Validar

-   **Equipement** : le permite definir el modelo de su equipo (en
    configurar solo para la creación manual de equipos,
    Jeedom automático configura este campo solo)

-   **Creación** : le da la fecha de creación del equipo

-   **Communication** : le da la fecha de la última comunicación
    con el equipo (puede estar vacío en el caso de un enchufe
    por ejemplo)

-   **Batterie** : nivel de batería del equipo

-   **Statut** : estado del equipo (puede ser tiempo de espera, por ejemplo)

-   **Pestaña de pedidos** :

-   el nombre que se muestra en el tablero

-   tipo y subtipo

-   la clave de la información si es una información o el código
    hexadecimal para enviar cuando es una acción. Las configuraciones
    permitir que estos campos se completen automáticamente (debe crear
    el equipo, elija la configuración y luego guarde)

-   El grupo permite una gestión fácil de los equipos de soporte
    la noción de grupo. Esto reemplaza la etiqueta \#GROUP \# en la cadena
    hexadecimal al ejecutar el comando

-   "Valor de retroalimentación de estado "y" Duración antes de la retroalimentación de estado" : permite
    para indicarle a Jeedom que después de un cambio en la información
    el valor debe volver a Y, X min después del cambio. Ejemplo : DENTRO
    el caso de un detector de presencia que emite solo durante un
    detección de presencia, es útil establecer por ejemplo 0
    valor y 4 en duración, de modo que 4 minutos después de una detección de
    movimiento (y si no ha habido noticias desde entonces) Jeedom
    restablece el valor de la información a 0 (no se detecta más movimiento)

-   Guardar historial : permite historizar los datos

-   Mostrar : permite mostrar los datos en el tablero

-   Evento : en el caso de RFXcom, esta casilla siempre debe ser
    marcado porque no puede consultar un módulo RFXcom

-   Unidad : unidad de datos (puede estar vacía)

-   min / max : límites de datos (pueden estar vacíos)

-   configuración avanzada (ruedas con muescas pequeñas) : Muestra
    La configuración avanzada del comando (método
    historia, widget ...)

-   Probar : Se usa para probar el comando

-   eliminar (firmar -) : permite eliminar el comando

Operación en equipos RFXcom
====================================

En la parte superior de la página de configuración de su equipo, tiene 3
botones que le permiten realizar ciertas opciones :

-   Duplicar : equipo duplicado

-   Configuración avanzada : mismo principio que para las órdenes, que
    permite la configuración avanzada de equipos

-   Borrar : Retira tu equipo

-   Guardar : Realiza una copia de seguridad de su equipo y cualquier
    cambios realizados

Inclusión de equipos RFXcom
================================

Agregar equipos RFXcom es muy simple, solo tiene que
modo de inclusión y espere a que el equipo envíe un mensaje, cuando
será el caso Jeedom le dirá que ha incluido nuevos equipos y
creará este automáticamente.

Lista de módulos compatibles.
=============================

Encontrará la lista no exhaustiva de módulos compatibles.
[aquí](https://jeedom.github.io/documentation/rfxcom/fr_FR/equipement.compatible)

Agregar una salida
=================

Este modo de funcionamiento es válido para enchufes, receptores de luz.,
etc. Vaya al menú "Complementos", luego "Protocolo de automatización del hogar" y
finalmente "RFXcom".

Haga clic en "Agregar" para agregar un módulo, nombre su módulo y
haga clic en "Ok".

Seleccione "Outlet - Predeterminado" en "Equipo", luego haga clic en
"Sauvegarder".

-   Vaya a la pestaña "Pedidos""

-   Pon tu módulo / socket en modo de aprendizaje. (Haga clic en el
    botón de aprendizaje para su módulo / socket. Algunas tomas
    no tiene botón, solo desenchufe el enchufe, luego
    vuelva a conectarlo y durante los primeros 3 segundos después
    el enchufe está en modo de aprendizaje).

-   Haga clic en "Probar" un pedido.

-   Si la conexión salió bien, puede hacer clic en
    "Guardar ", de lo contrario puede comenzar de nuevo
    Este paso.

Su módulo / socket ahora está conectado con JEEDOM, recuerde
activarlo y hacerlo visible para verlo aparecer en el
Dashboard.

Agregar una tienda somfy
======================

Desde el lanzamiento del nuevo módulo RFXcom RFXtrx433E, ahora es
posible controlar dispositivos Somfy RTS (RFY / RFU) desde Jeedom.
(Quién admite este módulo a través del complemento RFXcom)

Para agregar un nuevo dispositivo, vaya al menú Complementos
&gt; Protocole Domotique &gt; RFXcom

Haga clic en el botón + Agregar y asigne un nombre a su dispositivo. Ex
: « Veranda persiana ».

Vaya al dispositivo recién creado y en el menú desplegable
Equipement, choisir « RTS Store Somfy – Défaut », en profiter pour lui
defina un objeto principal y una categoría si lo desea y haga clic
en Guardar.

Los comandos útiles para gestionar la persiana son automáticamente
generado. Solo queda emparejar el obturador con este dispositivo
Jeedom Para hacer esto, presione el botón de emparejamiento en el control remoto
del obturador que desea pedir durante 2 a 3 segundos, hasta
la aleta hace un ligero viaje de regreso.

Una vez que el obturador ha indicado que está esperando una orden para
emparejamiento, haga clic en el botón Prueba correspondiente al pedido
Programa en Jeedom.

Para validar el aprendizaje del nuevo comando, el obturador
hacer un corto viaje de regreso.

Para realizar la prueba de inmediato, puede hacer clic en los botones Prueba
correspondants aux Comandos « Monter, Descendre, Stop ». Le bouton « My
» corresponde al comando Stop.

Active y haga visible el dispositivo con las casillas de verificación
para poder verlo y usarlo en el
dashboard.

Ahora puede pedir su componente Somfy RTS con Jeedom.

Preguntas frecuentes
====================

FAQ
===

>**Simule / reconozca un control remoto chino rfxcom (sin codificar).**
>
>   **Programación de controles remotos de código chino en Jeedom**
>
>En el complemento RFXCom → Gestión de protocolos RFXCom :
>
>-   NO marque Sin codificar
>
>-   Compruebe Lightning4
>
>Para recuperar los códigos del control remoto : Activa la opción
>"Guardar todos los mensajes "y recuperar Identificación presionando
>Teclas de control remoto que parecen mensaje :
>0913004C410A24015970, Subtipo = ARC, Id = 400A24 ... Ejemplo "Mensajes"
>un control remoto de 4 botones : 0913006D410A21015E70
>0913006E410A22015970 0913006F410A24015970 09130070410A28015970
>
>Para simular presionar el comando (enviar), elija un
>"Lightning4 (13) Equipo predeterminado". Luego agregue un
>Comando de tipo Acción / Falla y establezca el valor "Mensaje" en
>Identificación Logicial (tipo0913006D410A21015E70). El botón de prueba te permite
>verificar el correcto funcionamiento.
>
>Para la recepción, es imprescindible utilizar el comando automático
>generado por Jeedom (uno por clave) con el valor Id = 400A24 en el
>Campo Identificación en la parte superior izquierda, mientras selecciona un tipo de equipo
>"Lightning4 (13) Predeterminado". Es la información "Pulse" que se recibe en cada
>presione el control remoto y, por lo tanto, le permite activar eventos
>en Jeedom.

>**Caja de relés china ak-rk01-12 pilotada desde Jeedom**
>
>Para el control de relé de Jeedom live : poner al jinete en
>posición 1-2 (lado LED rojo y 3 bloques de terminales) para activar el modo Latch
>con control de encendido y apagado separado. En Jeedom, crea un pedido
>ON con un valor 09130038410B20015C70 (lo importante es el
>cadena en el medio 410B20 para ON y 410B21 para OFF. Es posible
>varíe los códigos con las primeras 4 letras 410B, pero mantenga el
>termina en 20 y 21 para los comandos ON y OFF. También podemos poner el
>puentee en 2-3 y use solo el primer comando para revertir
>Estado ON / OFF cada vez que se envía el pedido

>**No veo el puerto USB rfxcom**
>
>Asegúrese de que no tiene que instalar brltty (`sudo apt-get remove brltty` para eliminarlo)


>**Después de unas pocas horas / días ya no tengo actualizaciones para mis sondas, corrige un renacimiento del demonio**
>
>Verifique su cable USB (un cable USB defectuoso a menudo resulta en
>tipo de preocupaciones, tampoco debería ser demasiado largo),
>También verifique su fuente de alimentación, un concentrador USB es fuertemente
>conseillé

>**Tengo un mensaje que me dice que el puerto no existe**
>
>Compruebe que el puerto está configurado correctamente y que la configuración es
>guardado (debe guardarlo; de lo contrario, la modificación no se tiene en cuenta).

>**Mis sondas no se ven**
>
>Asegúrese de haber marcado la casilla para la creación automática de equipos.
>Comprueba que el demonio es lanzado.
>También es posible reiniciar el demonio de depuración para ver si
>recibe mensajes de sondas.
>También verifique que los protocolos correctos estén activados (tenga cuidado de no
>activar demasiado, de lo contrario tampoco funcionará).

>**Al comenzar en modo de depuración me sale el mensaje : "no se puede vincular la dirección del socket "o" No se puede asignar la dirección solicitada"**
>
>Esto probablemente se deba a una dirección IP incorrecta configurada en el menú General / administración / Configuración, sección "Configuración"
>red ", luego" Acceso interno "y URL o dirección IP.

>**El demonio se niega a comenzar.**
>
>Intenta iniciar el demonio en modo de depuración para ver el error.

>**Por qué la asociación de un socket es más compleja en Jeedom que en otras soluciones de automatización del hogar ?**
>
>En otras soluciones de automatización del hogar, a menudo es suficiente solo para
>haga clic en los botones del control remoto para poder controlar
>zócalo que el piloto de control remoto, por qué no es el caso bajo
>Jeedom ?
>
>Jeedom disocia el control remoto del zócalo, con el método anterior
>tus botones deben controlar el zócalo, y si rompes la asociación
>entre el zócalo y el control remoto, la solución de automatización del hogar ya no puede
>controlar la salida.
>
>Bajo Jeedom es diferente : la asociación es más compleja pero
>ya no es necesario que el control remoto tenga botones X monopolizados por
>control de enchufe. Estos botones se pueden usar para controlar un grupo
>plug mezclando varias tecnologías (Z-Wwave, Enocean y RFXcom por
>exemple).

>**Mi conector DIO no quiere asociarse con Jeedom**
>
>Esto generalmente ocurre cuando la memoria interna de la salida es
>saturada Para borrar la memoria de los enchufes DIO / Chacon (ellos
>no acepte más de 3 códigos diferentes) bajo Jeedom, debe
>creó un comando "reset" con el valor 0B110006 \#Identificación \# 09030070 En este
>momento, el led rojo parpadea dos veces, y el zócalo puede aceptar una nueva asociación con Jeedom.

>**La batería de mis sondas no sube correctamente**
>
>Compruebe que tiene un pedido de batería con "batería" de Id. Lógico en su equipo

>**Tengo el error [Errno 5] Error de entrada / salida**
>
>Este error es lamentablemente hardware (problema de comunicación con RFXcom). A menudo, esto se debe a un problema con la fuente de alimentación o el cable USB, por lo que puede intentar cambiar el cable USB y / o pasar por un concentrador USB con alimentación

>**No puedo reconocer algunos sensores a pesar de la activación del protocolo correcto**
>
> Verifique que el firmware esté actualizado. Entonces, si aún no es bueno, tienes que probar con rfxmng

>**Tengo el error Estado de espera de tiempo de espera**
>
> Esto generalmente ocurre en 2 casos :
>- Su módulo RFXCOM no está actualizado, vea [aquí](http://www.rfxcom.com/epages/78165469.sf/nl_NL/?ObjectPath=/Shops/78165469/Categories/Downloads)
>- Tomó el complemento RFXCOM mientras tenía un RFPLAYER, por lo que debe tomar el complemento RFPLAYER

>**Tengo problemas para volver a ensamblar los sensores y la única solución es reiniciar todo**
>
> Con la ayuda de Windows y el rfxmanager es necesario endurecer en el rfxcom la activación o no de los diferentes protocolos
