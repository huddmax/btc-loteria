#import <Foundation/Foundation.h>
#import <Metal/Metal.h>
#include <CommonCrypto/CommonDigest.h>
extern void prepare(const unsigned char *, unsigned *);
static id<MTLComputePipelineState> pipeline;
static id<MTLCommandQueue> queue;
static id<MTLBuffer> buffer;
#define CAP (1u<<23)
static int compare(const unsigned char *a,const unsigned char *b){
    for(int j=31;j>=0;j--) if(a[j]!=b[j]) return (int)a[j]-b[j];
    return 0;
}
// A share ends the range early. The caller resumes at the following nonce.
int metalScan(const unsigned char *h,unsigned start,unsigned count,
              const unsigned char *target,unsigned char *best,double *busy){
 @autoreleasepool {
    if(!count || count>CAP)return -1;
    if(!pipeline){
        id<MTLDevice> d=MTLCreateSystemDefaultDevice();
        if(!d)return -1;
        NSError *error=nil;
        NSString *source=[NSString stringWithContentsOfFile:@"lottery.metal" encoding:NSUTF8StringEncoding error:&error];
        if(!source)return -1;
        id<MTLLibrary> lib=[d newLibraryWithSource:source options:nil error:&error];
        if(!lib){NSLog(@"%@",error);return -1;}
        pipeline=[d newComputePipelineStateWithFunction:[lib newFunctionWithName:@"mine"] error:&error];
        queue=[d newCommandQueue];
        buffer=[d newBufferWithLength:4*CAP options:MTLResourceStorageModeShared];
    }
    if(!pipeline || !buffer || !queue)return -1;
    unsigned params[12];
    prepare(h,params);params[11]=start;
    id<MTLCommandBuffer> cmd=[queue commandBuffer];
    id<MTLComputeCommandEncoder> enc=[cmd computeCommandEncoder];
    [enc setComputePipelineState:pipeline];
    [enc setBuffer:buffer offset:0 atIndex:0];
    [enc setBytes:params length:sizeof params atIndex:1];
    [enc dispatchThreads:MTLSizeMake(count,1,1) threadsPerThreadgroup:MTLSizeMake(128,1,1)];
    [enc endEncoding];[cmd commit];[cmd waitUntilCompleted];
    *busy=cmd.GPUEndTime-cmd.GPUStartTime;
    if(cmd.status!=MTLCommandBufferStatusCompleted || *busy<=0)return -1;
    // Recompute every possible share or record in full, including prefix ties.
    unsigned *v=buffer.contents,cut,top;
    memcpy(&cut,target+28,4);memcpy(&top,best+28,4);
    unsigned char data[80],tmp[32],hash[32];
    memcpy(data,h,76);
    for(unsigned i=0;i<count;i++){
        if(i && v[i]>MAX(top,cut))continue;
        unsigned nonce=start+i;
        memcpy(data+76,&nonce,4);
        CC_SHA256(data,80,tmp);CC_SHA256(tmp,32,hash);
        if(memcmp(hash+28,v+i,4))return -1;
        if(compare(hash,best)<0){memcpy(best,hash,32);top=v[i];}
        if(compare(hash,target)<=0)return i;
    }
    return count;
 }
}
