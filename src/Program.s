//以下代码只在上电时运行一次,一般用于全局变量定义和上电初始化数据
//全局变量定义目前仅支持4字节有符号整形(int),不支持其他类型的全局变量声明,如需使用字符串类型可以在页面中使用变量控件来实现
//全局变量定义
int sys0=0,sys1=0,sys2=0
int restFlag=0
int restFlag1=0
int restFlag2=0
int enable_filment_check=0
int status_led1=0
int status_led2=1
int fan_flag=0
int filamentsens_flag=0
int losspage=0
int en_beep=0
int en_dim=1
int rest_count=0
int default_dim=5
int default_re_time=180
int factory_dim=100
int printing=0 //1 во время печати и паузы: сервис ставит, экран не гаснет
sets "eepstate",1
repo restFlag,1020
if(restFlag!=0x12345678)
{
  //初始化eeprom
  for(sys0=0;sys0<1020;sys0+=4)
  {
    wepo 0,sys0
  }
  //设置默认值
  losspage=1  //默认恢复主页
  en_beep=1   //默认有按键声音
  printpause.t0.txt="" //默认打印文件名
  restFlag2=0
  restFlag1=0
  printpause.printprocess.val=0
  printpause.printvalue.txt=""
  leveling.va1.val=0
  main.va0.val=0
  //写默认值
  wepo losspage,5
  wepo printpause.t0.txt,10
  wepo en_beep,50
  wepo restFlag2,100
  wepo restFlag1,105
  //wepo printpause.printprocess.val,110
  //wepo printpause.printvalue.txt,115
  wepo leveling.va1.val,120
  wepo en_dim,130
  //写标志值
  wepo 0x12345678,1020
}else
{
  //获取保存值
  repo losspage,5
  repo printpause.t0.txt,10
  repo en_beep,50
  repo restFlag2,100
  repo restFlag1,105
  //repo printpause.printprocess.val,110
  //repo printpause.printvalue.txt,115
  repo leveling.va1.val,120
  repo main.va0.val,125
  repo en_dim,130
}
baud=115200
//n3s-3: яркость (135) и время гашения в секундах (140) пишет страница set; 0 — по умолчанию
repo sys1,135
if(sys1==0)
{
  sys1=50
}
multiset.h0.val=sys1
repo sys1,140
if(sys1!=0)
{
  default_re_time=sys1
}
dim=multiset.h0.val
printh 00 00 00 ff ff ff 88 ff ff ff//输出上电信息到串口
com_star
page 0                       //上电刷新第0页
