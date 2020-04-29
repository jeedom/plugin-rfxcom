Plug-in para usar uma chave RFXcom com Jeedom. Este plugin
funciona local e remotamente (com o plugin Jeedom
Link)

O plug-in RFXcom permite que você se comunique com todos os periféricos
compatível com o módulo RFXCOM USB. Entre esses dispositivos estão
encontre as seguintes marcas : Oregon, LaCross, Chacon, X10, DI-O,
Blyss, etc.

Configuração do plugin
=======================

Depois de instalar o plugin, basta ativá-lo e colocar
porta no auto, depois de salvar o daemon deve iniciar. O plugin
já está configurado por padrão; você não precisa fazer mais nada.
No entanto, você pode modificar esta configuração. Aqui está o detalhe de
Configurações :

-   **Dependências** : esta parte fornece o status de dependências,
    se não estiverem bem, você pode iniciá-los manualmente ou
    espere 5 minutos, Jeedom irá lançá-los por si só.

-   **Demônio** : esta parte fornece o status do demônio, se não for
    não está bem, você pode iniciá-lo manualmente ou esperar 5 minutos,
    Jeedom irá lançá-lo por si só.

-   **Configuration** : esta parte permite que você configure os parâmetros
    plugin geral.

    -   *Proibir os seguintes IDs* : permite dar uma lista
        identificadores RFXcom para Jeedom, para que ele não crie
        equipamento correspondente. Os identificadores devem ser
        separados por espaços. Exemplo : "1356AD87 DB54AF".

-   **Demônio** : definições de configuração do daemon.

    -   *Porta RFXcom* : a porta USB na qual sua interface RFXcom
        está conectado.

        > **Tip**
        >
        > Se você não souber qual porta USB é usada, poderá
        > basta indicar "Auto". Mas cuidado com alguns módulos
        > pode entrar em conflito com a descoberta automática
        > (tipo teleinfo) e a seleção automática não funcionará.

    -   *Velocidade de comunicação* : velocidade de comunicação de
        Porta RFXcom.

        > **Tip**
        >
        > Deixe como padrão, a menos que use um antigo
        > modelo de controlador.

    -   \_Porta de soquete interna (modificação perigosa : deixa
        modificar a porta de comunicação interna do daemon.

        > **Important**
        >
        > Mude apenas se você souber o que está fazendo.

-   *Protocoles* : permite selecionar os protocolos ativos de
    a interface RFXcom.

    > **Important**
    >
    > Não ative todos, alguns sendo incompatíveis entre si, aqui está
    > a matriz de compatibilidade :

Para iniciar o daemon em depuração, é suficiente no nível de configuração
logs de plug-in para depurar, salvar e reiniciar o
Demônio.

> **Important**
>
> Nesse modo, o demônio é muito falador. Depois que a depuração termina, é
> não se esqueça de clicar em "Reiniciar" para sair do modo
> Depurar !!

Configuração do equipamento
=============================

A configuração do equipamento RFXcom pode ser acessada no menu
plugins protocolo de automação residencial. Você encontra aqui :

-   um botão para criar equipamento manualmente

-   um botão para alternar para o modo de inclusão

-   um botão para exibir a configuração do plug-in

-   um botão que fornece o status de saúde de todos os seus equipamentos
    RFXcom

-   finalmente abaixo você encontra a lista do seu equipamento

Ao clicar em um dos seus equipamentos, você chega na página
configuração do seu equipamento, incluindo 2 guias, equipamentos e
commandes.

-   **Guia Equipamento** :

-   **Nome do dispositivo RFXcom** : nome do seu equipamento RFXcom

-   **ID** : o ID do seu probe (a ser alterado apenas com o conhecimento
    causa)

-   **Activer** : torna seu equipamento ativo

-   **Visible** : torna visível no painel

-   **Objeto pai** : indica o objeto pai ao qual pertence
    o equipamento

-   **Categoria** : categorias de equipamentos (pode pertencer a
    várias categorias)

-   **Não verificar a bateria** : diga a Jeedom para não lhe contar
    alerta se o equipamento envia um quadro de bateria fraca
    (alguns módulos não lidam com essas informações corretamente e geram
    alertas falsos)

-   **Tempo máximo permitido entre 2 mensagens (min)** : o atraso máximo
    permitido entre 2 mensagens antes que a Jeedom declare o equipamento
    em timeout".

-   **Recuperar ID (troca de bateria)** : o RFXcom tem a particularidade
    para alterar o ID da sonda ao trocar a bateria, o Jeedom
    oferece um assistente para facilitar a operação. Você deve :

    -   troque a bateria da sua sonda

    -   aguarde a criação do Jeedom e vá para a nova sonda
        criado

    -   pressione o botão "Recuperar ID (trocar bateria)"

    -   Na janela, no menu suspenso, escolha a sonda antiga,

    -   Validar

-   **Equipement** : permite definir o modelo do seu equipamento (em
    configure apenas para criação manual de equipamentos,
    Jeedom automático configura esse campo sozinho)

-   **Criação** : fornece a data de criação do equipamento

-   **Communication** : fornece a data da última comunicação
    com o equipamento (pode estar vazio no caso de uma tomada
    por exemplo)

-   **Batterie** : nível de bateria do equipamento

-   **Statut** : status do equipamento (pode ser o tempo limite, por exemplo)

-   **Guia Pedidos** :

-   o nome exibido no painel

-   tipo e subtipo

-   a chave da informação, se é uma informação, ou o código
    hexadecimal para enviar quando é uma ação. As configurações
    permitir que esses campos sejam preenchidos automaticamente (você deve criar
    equipamento, escolha a configuração e salve)

-   O grupo permite fácil gerenciamento de equipamentos que suportam
    a noção de grupo. Isso substitui a tag \#GROUP \# na string
    hexadecimal ao executar o comando

-   "Valor do feedback do status "e" Duração antes do feedback do status" : permite
    para indicar a Jeedom que após uma alteração nas informações
    O valor deve retornar para Y, X min após a alteração. Exemplo : Dans
    no caso de um detector de presença que emite apenas durante um
    detecção de presença, é útil definir, por exemplo, 0
    valor e 4 de duração, de modo que 4 minutos após a detecção de
    movimento (e se não houver notícias desde então) Jeedom
    redefine o valor da informação para 0 (não é mais detectado movimento)

-   Historicizar : permite historiar os dados

-   Display : permite exibir os dados no painel

-   Evento : no caso da RFXcom, essa caixa deve sempre ser
    verificado porque você não pode consultar um módulo RFXcom

-   Unidade : unidade de dados (pode estar vazia)

-   min / max : limites de dados (podem estar vazios)

-   configuração avançada (pequenas rodas dentadas) : permite exibir
    a configuração avançada do comando (método
    história, widget ...)

-   Teste : permite testar o comando

-   excluir (assinar -) : permite excluir o comando

Operação em equipamentos RFXcom
====================================

Na parte superior da página de configuração do seu equipamento, você tem 3
botões que permitem executar determinadas opções :

-   Duplicar : equipamento duplicado

-   Configuração avançada : mesmo princípio que para as ordens, que
    permite configuração avançada de equipamentos

-   Remover : Retire o seu equipamento

-   Salvar : Faz o backup do seu equipamento e de qualquer
    mudanças feitas

Inclusão de equipamentos RFXcom
================================

A adição de equipamentos RFXcom é muito simples, basta você
modo de inclusão e aguarde o equipamento enviar uma mensagem, quando
será o caso da Jeedom lhe dizer que incluiu novos equipamentos e
criará este automaticamente.

Lista de módulos compatíveis
=============================

Você encontrará a lista não exaustiva de módulos compatíveis
[aqui](https://jeedom.github.io/documentation/rfxcom/fr_FR/equipement.compatible)

Adicionar uma tomada
=================

Este modo de operação é válido para tomadas, receptores de luz,
etc. Vá para o menu "Plug-ins", depois para "Protocolo de automação residencial" e
finalmente "RFXcom".

Clique em "Adicionar" para adicionar um módulo, nomeie seu módulo e
clique em "Ok".

Selecione "Saída - Padrão" em "Equipamento" e clique em
"Sauvegarder".

-   Vá para a guia "Pedidos""

-   Coloque seu módulo / soquete no modo de aprendizado. (Clique no
    botão de aprendizado para o seu módulo / soquete. Alguns leva
    não tem botão, basta desconectar o plugue e depois
    reconecte-o e nos primeiros 3 segundos após
    o plugue está no modo de aprendizagem).

-   Clique em "Testar" um pedido.

-   Se a conexão correu bem, você pode clicar em
    "Salvar ", caso contrário, você pode começar novamente
    esta etapa.

Seu módulo / soquete agora está conectado ao JEEDOM, lembre-se de
ativá-lo e torná-lo visível para vê-lo aparecer no
Dashboard.

Adicionar uma loja somfy
======================

Desde o lançamento do novo módulo RFXcom RFXtrx433E, agora é
possível controlar dispositivos Somfy RTS (RFY / RFU) da Jeedom.
(Quem suporta este módulo através do plugin RFXcom)

Para adicionar um novo dispositivo, acesse o menu Plugins
&gt; Protocole Domotique &gt; RFXcom

Clique no botão + Adicionar e dê um nome ao seu dispositivo. Ex
: « Veneziana ».

Vá para o dispositivo recém-criado e no menu suspenso
Equipement, choisir « RTS Store Somfy – Défaut », en profiter pour lui
defina um objeto pai e uma categoria, se desejar, e clique em
em Salvar.

Os comandos úteis para gerenciar o obturador do rolo são automaticamente
gerado. Resta apenas emparelhar o obturador com este dispositivo
Jeedom. Para fazer isso, pressione o botão de emparelhamento no controle remoto
do obturador que você deseja solicitar por 2 a 3 segundos, até
a aba faz uma pequena viagem de volta.

Depois que o obturador indicar que está aguardando um pedido de
pareamento, clique no botão Teste correspondente à ordem
Programa em Jeedom.

Para validar o aprendizado do novo comando, o obturador será
faça uma pequena viagem de volta.

Para testar imediatamente, você pode clicar nos botões de teste
correspondants aux Comandos « Monter, Descendre, Stop ». Le bouton « My
» corresponde ao comando Stop.

Ative e torne visível o dispositivo com as caixas de seleção
para poder visualizá-lo e usá-lo no
dashboard.

Agora você pode solicitar o seu componente Somfy RTS com o Jeedom.

Perguntas frequentes
====================

FAQ
===

>**Simular / reconhecer um controle remoto chinês rfxcom (não codificado).**
>
>   **Programação de controles remotos de código chinês no Jeedom**
>
>No plugin RFXCom → Gerenciamento de protocolos RFXCom :
>
>-   NÃO marque Não codificado
>
>-   Verificar relâmpago4
>
>Para recuperar os códigos do controle remoto : Ative a opção
>"Salvar todas as mensagens "e recuperar IDs pressionando
>Teclas de controle remoto que se parecem com Mensagem :
>0913004C410A24015970, Subtipo = ARC, Id = 400A24… Exemplo "Mensagens""
>um controle remoto de 4 botões : 0913006D410A21015E70
>0913006E410A22015970 0913006F410A24015970 09130070410A28015970
>
>Para simular pressionar o comando (enviar), escolha um
>"Lightning4 (13) Equipamento padrão". Em seguida, adicione um
>Comando tipo Ação / Falha e defina o valor "Mensagem" em
>ID oficial (tipo0913006D410A21015E70). O botão de teste permite que você
>verifique o funcionamento adequado.
>
>Para recepção, é imperativo usar o comando auto
>gerado por Jeedom (um por chave) com o valor Id = 400A24 no
>ID no canto superior esquerdo, ao selecionar um tipo de equipamento
>"Lightning4 (13) Padrão". É a informação "Pulse" que é recebida em cada
>pressione o controle remoto e, portanto, permite disparar eventos
>em Jeedom.

>**Caixa de revezamento chinesa ak-rk01-12 pilotada a partir de Jeedom**
>
>Para controle de relé do Jeedom live : colocar o piloto
>posição 1-2 (lado vermelho do LED e 3 blocos de terminais) para ativar o modo Trava
>com controle ON e OFF separado. Na Jeedom, crie um pedido
>ON com um valor 09130038410B20015C70 (o que é importante é o
>corrente no meio 410B20 para ON e 410B21 para OFF. É possível
>varie os códigos com as 4 primeiras letras 410B, mas mantenha o
>termina em 20 e 21 para comandos ON e OFF. Também podemos colocar o
>jumper em 2-3 e use apenas o primeiro comando para reverter
>Status ON / OFF cada vez que o pedido é enviado

>**Não vejo a porta USB do rfxcom**
>
>Verifique se você não possui o brltty para instalar (`sudo apt-get remove brltty` para removê-lo)


>**Depois de algumas horas / dias, não tenho mais nenhuma atualização das minhas sondas, um renascimento do demônio corrige**
>
>Verifique seu cabo USB (um cabo USB ruim geralmente resulta em
>tipo de preocupações, também não deve demorar muito),
>Além disso, verifique sua fonte de alimentação, um hub USB é fortemente
>conseillé

>**Eu tenho uma mensagem dizendo que a porta não existe**
>
>Verifique se a porta está configurada corretamente e se a configuração está
>salvo (você deve salvar, caso contrário a modificação não será levada em consideração).

>**Minhas sondas não são vistas**
>
>Verifique se você marcou a caixa de criação automática de equipamento.
>Verifique se o demônio é lançado.
>Também é possível reiniciar o daemon de depuração para ver se ele
>recebe mensagens de análises.
>Verifique também se os protocolos corretos estão ativados (tenha cuidado para não
>ativar demais, caso contrário, também não funcionará).

>**Ao iniciar no modo de depuração, recebo a mensagem : "não é possível vincular o endereço do soquete "ou" Não é possível atribuir o endereço solicitado"**
>
>Provavelmente, isso se deve a um endereço IP incorreto configurado no menu Geral / administração / Configuração, seção "Configuração"
>rede ", depois" Acesso interno "e URL ou endereço IP.

>**O demônio se recusa a começar**
>
>Tente iniciar o daemon no modo de depuração para ver o erro.

>**Por que a associação de um soquete é mais complexa no Jeedom do que em outras soluções de automação residencial ?**
>
>Em outras soluções de automação residencial, geralmente é suficiente apenas
>clique nos botões no controle remoto para poder controlar o
>tomada que o piloto do controle remoto, por que não é o caso sob
>Jeedom ?
>
>Jeedom dissocia o controle remoto do soquete, com o método anterior
>seus botões devem controlar o soquete e, se você quebrar a associação
>entre o soquete e o controle remoto, a solução de automação residencial não pode mais
>controlar a tomada.
>
>Sob Jeedom é diferente : a associação é mais complexa, mas
>não é mais necessário que o controle remoto tenha botões X monopolizados por
>controle de tomada. Esses botões podem ser usados para controlar um grupo
>mistura de várias tecnologias (Z-Wwave, Enocean e RFXcom da
>exemple).

>**Meu plug DIO não deseja associar ao Jeedom**
>
>Isso geralmente acontece quando a memória interna da tomada é
>saturado. Para apagar a memória dos soquetes DIO / Chacon (eles
>não aceite mais de 3 códigos diferentes) no Jeedom, você deve
>criou um comando "reset" com o valor 0B110006 \#ID \# 09030070 Neste
>momento, o led vermelho pisca duas vezes e o soquete pode aceitar uma nova associação com o Jeedom.

>**A bateria das minhas sondas não sobe corretamente**
>
>Verifique se você solicitou a bateria com a "bateria" lógica do seu equipamento

>**Eu tenho o erro [Erro 5] Erro de entrada / saída**
>
>Infelizmente, este erro é hardware (problema de comunicação com a RFXcom). Geralmente, isso ocorre devido a um problema com a fonte de alimentação ou o cabo USB, para que você possa tentar mudar o cabo USB e / ou passar por um hub USB energizado

>**Não consigo reconhecer algum sensor apesar da ativação do protocolo correto**
>
> Verifique se o firmware está atualizado. Então, se ainda não é bom, você deve testar com rfxmng

>**Estou com o erro Status do tempo limite em espera**
>
> Isso geralmente acontece em 2 casos :
>- O seu módulo RFXCOM não está atualizado, consulte [aqui](http://www.rfxcom.com/epages/78165469.sf/nl_NL/?ObjectPath=/Shops/78165469/Categories/Downloads)
>- Você usou o plug-in RFXCOM enquanto possui um RFPLAYER, portanto, você deve usar o plug-in RFPLAYER

>**Tenho problemas para montar os sensores e a única solução é reiniciar tudo**
>
> Com a ajuda do windows e do rfxmanager, é necessário fortalecer no rfxcom a ativação ou não dos diferentes protocolos
