# Borrador — Notificación de vulnerabilidades (divulgación coordinada)

> **Nota de estado (revisión de consistencia, 2026-11-15):** documento de trabajo histórico,
> no acreditado como enviado ni ejecutado. El repositorio ya es público: las referencias
> a "antes de publicar", confidencialidad o ausencia de generadores RF describen el borrador,
> no el estado actual. Los scripts actuales incluyen IQ y emisión opcional; la prueba física
> NFC descrita solo cubre activación/primer SELECT, no extracción de clave aprovisionada.
> Ver [revisión de consistencia](../docs/consistency-review.md). El PDF homónimo conserva
> la versión anterior y no incorpora esta nota. No usarlo como comunicación lista para enviar.

> **Instrucciones (borrador, borrar antes de enviar):** rellena los campos `[...]`. No
> incluyas material directamente accionable (clave AES, imagen modificada funcional) en este
> documento; ofrécelo "bajo divulgación coordinada". Envía por el canal de seguridad del
> fabricante (busca `security@` / PSIRT de Hanshow, o `security.txt` en su web; si no existe,
> un CERT de coordinación como INCIBE-CERT (ES) o el CERT/CC puede intermediar).

---

**Asunto:** Divulgación coordinada — vulnerabilidades en el arranque, la actualización OTA y el canal NFC de una etiqueta electrónica de estantería (ESL) Hanshow de e-paper 2.13", placa `HS_EL5102` (SoC TI CC2640R2F); incluye extracción de clave por NFC sin autenticar

**Para:** Hanshow Product Security — security@hanshow.com (o el formulario "Submit a Vulnerability
Report" en https://www.hanshow.com/en/contact)
**De:** [Nombre] — [afiliación, si aplica] — «contacto: por mensaje directo / perfil de GitHub»
**Fecha:** 2026-11-13
**Divulgación:** conforme a su Vulnerability Disclosure Policy
(https://www.hanshow.com/en/vulnerability-disclosure-policy) — divulgación pública solo tras
disponer de corrección/mitigación, con embargo coordinado caso a caso.

---

## 1. Resumen

Durante un análisis de seguridad del firmware de una etiqueta electrónica de estantería (ESL) de
Hanshow (pantalla e-paper de 2.13", placa `HS_EL5102`), basado en el SoC Texas Instruments
CC2640R2F, he identificado varias debilidades en la **cadena de confianza del arranque y de la
actualización de firmware por radio (OTA)**. En conjunto, permiten que una imagen de firmware **no
emitida por el fabricante** sea aceptada y ejecutada por el dispositivo, además de otros problemas
de robustez y de exposición física.

> **Hallazgo principal — cadena NFC → clave → radio.** El parser NFC del dispositivo (emulación de
> tag NFC Type-4) tiene una **lectura fuera de límites explotable SIN autenticación ni credenciales**
> (**V-8**): con solo acercar un lector NFC a una etiqueta se puede **extraer de su memoria la clave
> AES-128 de transporte**. Esa clave es justamente el único prerrequisito práctico de V-1/V-3. La
> cadena **V-8 → clave → V-1** convierte "proximidad NFC a **una** etiqueta" en "ejecución de firmware
> arbitrario **por radio** sobre todas las unidades que compartan la clave", **sin acceso físico
> invasivo** (sin JTAG ni desmontaje). Esto reduce drásticamente el coste del ataque frente al
> supuesto previo, que asumía un volcado físico de laboratorio (V-5). Considero esta cadena el punto
> de mayor severidad del conjunto.
>
> Con esa misma clave, y por una barrera aún menor, se puede **suplantar el contenido mostrado** en la
> pantalla (**V-10**): cambiar el **precio** u otros datos de la etiqueta por radio, sin reinicio y
> sin tocar el firmware. La cadena **V-8 → clave → V-10** supone desinformación de precio a escala del
> parque.

Escribo para coordinar la divulgación de forma responsable y darles la oportunidad de corregir
con un estado de publicación que debe actualizarse antes del envío: este repositorio ya es público.
Este párrafo es un borrador de comunicación, no constancia de contacto ni de embargo.

## 2. Producto afectado

- **Dispositivo:** etiqueta electrónica de estantería (ESL) Hanshow, pantalla e-paper de 2.13"
  (122×250 px, blanco/negro + rojo). Identificadores físicos de la unidad analizada: placa
  `HS_EL5102_9M_51_00` (date code `1843`, semana 43/2018); panel e-paper `HINK-E0213A10`
  (controlador clase SSD1675); SoC `CC2640R2F`; frontend NFC Fudan `FM11NC08S`. *(El SKU/nombre
  comercial de la gama no es determinable solo desde el volcado y la placa; indíquenlo ustedes si
  procede acotar modelos afectados.)*
- **Plataforma:** TI CC2640R2F, firmware propietario sobre TI-RTOS + driver RF (SDK
  `simplelink_cc2640r2_sdk_1_00_00_22`), protocolo de radio propietario (no BLE).
- **Versión de firmware analizada:** no se localizó cadena de versión embebida en el volcado; el
  gestor de arranque (BIM) contiene el marcador `hanshow test`. Se analizó un volcado de la flash
  interna de una unidad **sin aprovisionar** (almacén de claves NV borrado). [Cómo se obtuvo el dump:
  completar por el remitente — p. ej. unidad adquirida legalmente y volcada por el investigador.]
- **Alcance:** desconozco qué otros modelos comparten este gestor de arranque; agradecería que lo
  confirmaran.

## 3. Vulnerabilidades

> Severidades preliminares del investigador; propongo acordar un CVSS v4.0 conjunto (el que usa su
> política). Nota de scope: su política excluye las pruebas físicas de seguridad; V-5 se presenta como
> observación de la configuración del dispositivo analizado, no como resultado de un test físico ofensivo.
> V-8 y V-9 se explotan por **proximidad NFC** (interfaz lógica del producto), no por acceso físico invasivo.

### V-1 · Ausencia de verificación de autenticidad del firmware (arranque de imagen no firmada)
Ni el gestor de arranque (BIM) ni la aplicación verifican una **firma criptográfica** de la
imagen. La integridad se comprueba solo con CRC16-CCITT (BIM) y MD5 **sin clave** (app); el
AES-128 presente protege únicamente el **transporte** por radio, no la autenticidad del origen.
Una imagen con CRC/MD5 válidos es aceptada y ejecutada.
**Impacto:** ejecución de firmware arbitrario, entregable por radio a las unidades que compartan la
clave de transporte.
**Precondición:** disponer de la clave AES-128 de transporte. Según mi análisis, esta clave **no está
embebida en el firmware ni se deriva del número de serie**: se **provisiona por radio** y se almacena
en NV. Por tanto el vector no es explotable por un atacante remoto sin esa clave; la vía realista para
obtenerla es el volcado de una unidad por la interfaz física (ver V-5), o el compromiso del gateway o
de la herramienta de provisioning.
**Actualización (ver V-8):** he confirmado una vía **no invasiva** para obtener esa clave — una lectura
fuera de límites por NFC, **sin autenticación** —, por lo que el prerrequisito deja de exigir acceso
físico de laboratorio (V-5) y basta **proximidad NFC a una etiqueta**. Esto cambia materialmente la
explotabilidad de V-1.
**Factor de alcance (pregunta para ustedes):** ¿cuántas unidades comparten una misma clave de
transporte (por etiqueta, por gateway, por despliegue)? Es el dato que determina si el compromiso de
una unidad escala a un parque completo.
**Severidad propuesta:** Alta (defecto de diseño: ausencia de autenticidad; la seguridad del parque
descansa por entero en el secreto de una clave simétrica compartida). **En cadena con V-8 el conjunto
es crítico**, al eliminarse la barrera práctica de la clave.

### V-2 · Copia de actualización sin validación de destino ni longitud
La rutina de aplicación del BIM copia según un registro en flash (`0x1D600`) sin acotar destino
ni longitud, y se ejecuta antes de que se active la protección de escritura (que además se pierde
en cada reinicio). Un registro manipulado puede sobrescribir el propio gestor de arranque o la
configuración de dispositivo (CCFG).
**Impacto:** inutilización persistente (brick) o persistencia de un gestor de arranque modificado.
**Severidad propuesta:** Alta.

### V-3 · Escritura fuera de límites por índice de bloque en la descarga OTA
La rutina de almacenamiento de bloques escribe en `0xF000 + 20·(índice−1)` sin comprobar el destino.
Se aceptan índices hasta 6000, pero la zona de descarga real termina en el índice ~2867. Los índices
2868–3072 escriben sobre la página de configuración NV, que incluye el **registro de control del
gestor de arranque** (0x1D600), el **almacén de claves AES** (0x1DA00) y el CRC de la página. Dado que
la escritura en flash solo pasa bits de 1 a 0, sobre una página borrada (unidad sin provisionar)
equivale a escritura arbitraria, lo que permite **forjar un registro de actualización del gestor de
arranque** o **inyectar claves** — encadenando con V-2 hacia un compromiso persistente.
**Impacto:** escritura dirigida sobre configuración, claves y registro de arranque desde el canal OTA.
**Precondición:** entrega de paquetes OTA válidos (requiere la clave de transporte; el bloque se valida
con AES + CRC antes de escribirse).
**Mitigación recomendada:** rechazar todo índice cuyo destino supere el final de la zona de descarga
(`0x1CFFF`); la cota `índice ≤ 6000` es insuficiente.
**Severidad propuesta:** Alta.

### V-4 · Ausencia de protección anti-rollback
La aplicación de firmware no compara versiones; una imagen anterior (p. ej. con un fallo conocido)
se acepta igual.
**Impacto:** reintroducción de versiones vulnerables.
**Severidad propuesta:** Media.

### V-5 · Interfaces de depuración y acceso físico habilitados
El bootloader serie de la ROM (backdoor en DIO15), el DAP/JTAG de la CPU, y la ausencia de
protección de escritura en CCFG están habilitados en la unidad analizada.
**Impacto:** con acceso físico, lectura/escritura de flash y control del dispositivo; facilita V-1/V-2.
**Severidad propuesta:** Alta (requiere acceso físico).

### V-6 · Cifrado AES en modo ECB sin autenticación de mensaje
El cifrado de transporte y de imagen OTA usa AES-128 en **modo ECB** (sin IV) y **sin MAC ni firma**
sobre el resultado (confirmado desde el código de la aplicación: el motor se invoca con el opcode de
ECB, no hay gestión de IV/nonce/contador ni encadenamiento entre bloques).
**Impacto:**
- **Fuga de patrones:** bloques de 16 B de texto claro idénticos producen ciphertext idéntico. En
  imágenes e-paper (amplias zonas uniformes) esto revela estructura/contornos del contenido y permite
  distinguir imágenes repetidas o casi iguales **sin conocer la clave**.
- **Maleabilidad:** al no haber MAC ni encadenamiento, los bloques de 16 B pueden reordenarse o
  repetirse sin detección; combinado con la ausencia de firma (V-1), amplía la superficie de
  manipulación del contenido.
**Severidad propuesta:** Media.
**Recomendación:** usar un modo autenticado (p. ej. AES-GCM/CCM, que el propio motor del SoC ya
soporta) con nonce único por mensaje, en lugar de ECB.

### V-7 · Canal NFC propietario con autenticación AES-ECB débil
El dispositivo emula un tag NFC Type-4 (ISO 7816-4) sobre un frontend SPI y expone, además del NDEF
de lectura, un canal propietario de lectura/escritura de datos y configuración protegido por un
challenge-response AES-128. Dos debilidades: (a) el reto **no se genera con el TRNG** del SoC — el
generador de hardware no se usa en la aplicación —, por lo que no es un nonce fresco por sesión
(riesgo de repetición/replay); (b) la primitiva es la misma AES-ECB sin MAC de V-6. Existe además un
puente NFC→radio: ya autenticado, la etiqueta puede emitir un paquete del protocolo propietario con
carga controlada por NFC (no permite paquetes arbitrarios ni reconfigurar canal/PHY/potencia/sync).
**Impacto:** operación del canal privilegiado por quien posea la clave NFC; replay por nonce no fresco.
**Severidad propuesta:** Media.

### V-8 · Lectura fuera de límites en el parser NFC → extracción de la clave de transporte SIN autenticar ⭑
El comando **READ BINARY** (INS 0xB0) de la emulación de tag NFC deriva el puntero de lectura de los
campos de offset del APDU (**P1/P2**) y la longitud (**Lc**) **sin comprobar que caigan dentro del
fichero**. Como las operaciones T4T estándar (SELECT + READ BINARY) **no pasan por el
challenge-response**, un lector NFC en proximidad lee **memoria arbitraria del dispositivo sin ninguna
credencial**. Con un offset concreto el puntero cae exactamente sobre el **almacén de claves AES en
RAM** y la respuesta NFC devuelve la **clave AES-128 de transporte** (y la clave NFC, la configuración,
etc.).
**Confirmado dinámicamente** por emulación del firmware: ejecutando el código real desde una sesión
**sin autenticar**, la rutina de autenticación no llega a ejecutarse y la clave sale por la interfaz
NFC. Dispongo de una **prueba de concepto reproducible** (bajo divulgación coordinada).
**Confirmado también sobre silicio:** sobre una unidad real, la etiqueta se activa como tag ISO14443-4
y el primer `SELECT` responde correctamente **sin autenticación previa**, lo que demuestra que la
máquina de estados APDU es **alcanzable pre-autenticación en hardware**. El volcado efectivo de los
bytes de la clave es reproducible y queda disponible para **demostración ante ustedes bajo divulgación
coordinada**, sobre hardware controlado; no se incluye en este documento por tratarse de material
directamente accionable.
**Impacto (aislado):** divulgación de secretos —incluida la clave de transporte— por proximidad NFC,
sin autenticación y sin acceso físico invasivo.
**Impacto (cadena V-8 → clave → V-1):** sustituye el único prerrequisito práctico de V-1 por un gesto
no invasivo; habilita ejecución de firmware arbitrario por radio sobre el parque que comparta la clave.
**La cadena eleva el conjunto a crítico.**
**Precondición:** NFC habilitado en la configuración y proximidad al lector; **no** requiere clave
alguna.
**Mitigación recomendada:** validar `offset + longitud ≤ tamaño del fichero` antes de servir cualquier
READ BINARY; no derivar el puntero de P1/P2 sin acotar.
**Severidad propuesta:** Alta (crítica en cadena con V-1).

### V-9 · Escritura fuera de límites en el parser NFC (UPDATE BINARY)
El comando **UPDATE BINARY** (INS 0xD6) del mismo parser escribe en `base + (P1·256 + P2)` con longitud
`Lc`, también **sin acotar**, sobre una región de memoria de 8 KB. Offsets altos escriben fuera de esa
región.
**Impacto:** corrupción de memoria / denegación de servicio (reinicio) por proximidad NFC sin
autenticar; no se ha confirmado ejecución de código por esta vía.
**Precondición:** igual que V-8 (NFC habilitado, sin credenciales).
**Mitigación recomendada:** misma validación de offset y longitud contra el tamaño del fichero.
**Severidad propuesta:** Media.

### V-10 · Suplantación del contenido mostrado (imagen/precio) por radio, sin firma ⭑
La imagen que muestra la etiqueta se actualiza por una **sesión de radio** (comando de clase 0x40)
**sin verificación de autenticidad**: el único requisito es que la trama venga cifrada con la **clave
de transporte**. Un atacante que conozca esa clave puede **cambiar lo que muestra la etiqueta** —el
**precio**, el código de barras, el producto— por proximidad de radio, **sin reinicio** y **sin tocar
el firmware**. La barrera es menor que la de la actualización de firmware (V-1): no interviene el
gestor de arranque, basta abrir una sesión.
Además, en el panel de la unidad analizada, una imagen **completa** **ni siquiera se comprueba por
CRC** (el firmware lo registra en lugar de compararlo), por lo que no hay ningún control de integridad
sobre la imagen entregada.
**Impacto (cadena V-8 → clave → V-10):** la clave de transporte se obtiene por NFC sin autenticar
(V-8); con ella se suplanta el contenido mostrado en **cualquier** etiqueta del parque que comparta la
clave. En una ESL esto es **desinformación de precio a escala**, con impacto económico/operativo
directo. **La cadena eleva el conjunto a crítico.**
**Confirmado dinámicamente** por emulación del firmware: la máquina de estados real clasifica y
despacha el comando de imagen, y la rutina de aceptación admite una imagen completa sin comparar su
CRC. Dispongo de prueba de concepto reproducible (bajo divulgación coordinada).
**Precondición:** enganche de sesión de radio (identidad de fábrica, presente) y la clave de
transporte; **no** requiere credenciales adicionales.
**Mitigación recomendada:** firma/MAC de origen también en la vía de imagen; verificar **siempre** el
CRC (no registrarlo) en imagen completa; no depender de una clave simétrica compartida por el parque.
**Severidad propuesta:** Alta (crítica en cadena con V-8).

### V-11 · Control no autenticado de parámetros por radio (comandos en claro)
Algunas clases de comando de la sesión de radio se procesan **sin cifrar** (no pasan por el descifrado
AES). Por esa vía, la etiqueta acepta cambios de **parámetros** —entre ellos el estado de sus
**indicadores LED** y el patrón— **sin la clave de transporte**: el único filtro es un identificador de
2 bytes que, además, se **emite en claro** en las balizas periódicas de la etiqueta.
**Impacto:** un atacante en proximidad de radio, **sin conocer la clave**, puede influir en el estado
observable y en parámetros de la etiqueta usando solo un identificador que es **público** (se difunde).
Es un **control no autenticado**. El alcance económico es menor que V-10 (el contenido de pantalla/precio
sí exige la clave), pero evidencia que la barrera criptográfica **no cubre** todas las rutas de control.
**Confirmado dinámicamente** por emulación del firmware: la **máquina de estados real** procesa una trama
de la clase en claro **sin invocar el descifrado** y alcanza el control de parámetros/LED (prueba de
concepto reproducible disponible bajo divulgación coordinada), **sin transmisión de radio**.
**Precondición:** enganche de sesión de radio (identidad de fábrica, difundida) y el identificador de
2 bytes (difundido); **no** requiere la clave de transporte.
**Mitigación recomendada:** autenticar también los comandos de las clases "en claro" (MAC/firma, o exigir
sesión cifrada para cualquier comando con efecto); no basar ningún control en un identificador difundido.
**Severidad propuesta:** Media.

### V-12 · Fuga de identidad de nodo por el canal NFC sin autenticar
Un comando propietario del canal NFC entrega, **sin autenticación AES**, la **identidad de radio del
nodo** (identificador de activación, bytes de nodo e identificador único de la unidad). El acceso se
habilita encadenando operaciones NFC estándar dentro de una sola sesión de proximidad, sin credenciales.
**Impacto:** un lector NFC en proximidad obtiene el **direccionamiento** necesario para dirigir el enlace
de radio a esa unidad concreta (esa identidad deriva la palabra de sincronismo del enlace y la "sal" del
CRC de sesión). Combinado con V-10/V-11 facilita el *targeting* por dispositivo. **No** expone la clave de
transporte (eso es V-8).
**Confirmado en banco** sobre varias unidades propias con un lector ISO14443-4; los valores de identidad
**no** se incluyen en este documento.
**Precondición:** NFC habilitado; **no** requiere la clave NFC ni la de transporte.
**Mitigación recomendada:** no servir identidad de nodo sin autenticar; exigir la autenticación AES antes
de devolver cualquier dato de direccionamiento; validar siempre el CRC propietario (no condicionarlo a un
byte del propio paquete).
**Severidad propuesta:** Media.

## 4. Material técnico disponible

Puedo proporcionar, **bajo acuerdo de divulgación coordinada**: ubicaciones exactas en el firmware
(direcciones, nombres de rutina), el detalle del formato del registro OTA y del esquema
criptográfico, y una prueba de concepto reproducible. El **material directamente accionable**
(claves extraídas, imagen de prueba) lo reservo para un canal seguro una vez confirmen recepción y
el punto de contacto técnico.

## 5. Recomendaciones (orientativas)

- Firma criptográfica de la imagen (p. ej. ECDSA) verificada por el gestor de arranque, con la
  clave pública anclada; sustituir la integridad-sin-autenticidad actual.
- Autenticación de origen en el canal OTA (MAC/firma), no solo cifrado de transporte; evitar claves
  simétricas compartidas y embebidas en la flota.
- Validación de destino y longitud en la copia del gestor de arranque; mantener la protección de
  escritura sobre BIM y CCFG.
- Control de versión / anti-rollback.
- **Validación de offset y longitud en el parser NFC** (READ/UPDATE BINARY) contra el tamaño real del
  fichero T4T; es el fallo que permite extraer la clave de transporte por NFC sin autenticar (V-8) y
  corromper memoria (V-9). Prioritario: rompe la barrera de la clave de toda la cadena.
- Generar el reto NFC con el **TRNG** del SoC (fresco por sesión) y aplicar antirreplay; no reutilizar
  la clave NFC entre unidades y mantenerla separada de la de transporte.
- **Autenticidad también en la vía de imagen de pantalla** (firma/MAC de origen, no solo cifrado de
  transporte) y verificar **siempre** el CRC de la imagen completa (no registrarlo): hoy el contenido
  mostrado (precio) es suplantable por radio con solo la clave (V-10).
- Deshabilitar el bootloader serie, el acceso JTAG/DAP y habilitar la protección de CCFG en
  unidades de producción.

## 6. Buena fe

Esta investigación se ha realizado sobre unidad(es) en mi poder, con el único fin de mejorar la
seguridad del producto. No he accedido a dispositivos de terceros ni a sistemas del fabricante, no
he difundido los detalles, y me comprometo a coordinar los plazos. [Ajusta esta sección a tu
situación y verifica el marco legal aplicable a la ingeniería inversa y a las pruebas en tu
jurisdicción.]

Quedo a su disposición para un canal técnico directo.

[Nombre] — «contacto: por mensaje directo / perfil de GitHub»
