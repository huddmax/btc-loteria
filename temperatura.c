#include <CoreFoundation/CoreFoundation.h>
#include <stdio.h>
extern CFTypeRef IOHIDEventSystemClientCreate(CFAllocatorRef);
extern CFArrayRef IOHIDEventSystemClientCopyServices(CFTypeRef);
extern CFTypeRef IOHIDServiceClientCopyProperty(CFTypeRef,CFStringRef);
extern CFTypeRef IOHIDServiceClientCopyEvent(CFTypeRef,long,int,int);
extern double IOHIDEventGetFloatValue(CFTypeRef,int);
int main(void){
 CFTypeRef c=IOHIDEventSystemClientCreate(NULL);
 if(!c)return 1;
 CFArrayRef a=IOHIDEventSystemClientCopyServices(c);
 if(!a)return 1;
 for(int i=0;i<CFArrayGetCount(a);i++){
  CFTypeRef s=CFArrayGetValueAtIndex(a,i);
  CFStringRef name=IOHIDServiceClientCopyProperty(s,CFSTR("Product"));
  char buf[256];
  if(!name||!CFStringGetCString(name,buf,sizeof buf,kCFStringEncodingUTF8))continue;
  CFTypeRef e=IOHIDServiceClientCopyEvent(s,15,0,0);
  if(e)printf("%.1f %s\n",IOHIDEventGetFloatValue(e,15<<16),buf);
 }
}
