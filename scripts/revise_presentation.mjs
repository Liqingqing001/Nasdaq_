import fs from 'node:fs/promises';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
import {execFileSync} from 'node:child_process';
import {FileBlob,PresentationFile} from '@oai/artifact-tool';

const root=process.env.NASDAQ_PROJECT_ROOT||process.cwd();
const build=path.join(root,'.cache/revision-1212');
const skill=process.env.PRESENTATION_SKILL;
if(!skill)throw new Error('Set PRESENTATION_SKILL to the bundled presentation skill directory');
const {finalizePresentation,makeSpeakerNotesParagraphs}=await import(pathToFileURL(path.join(skill,'container_tools/artifact_tool_utils.mjs')));
const {defineLayoutSlot,fillLayoutSlot,addSlideNumber}=await import(pathToFileURL(path.join(skill,'container_tools/native_layout_slots.mjs')));
const source=path.join(root,'submission/202400702062-李晴-项目汇报.pptx');
const p=await PresentationFile.importPptx(await FileBlob.load(source));
const content=JSON.parse(await fs.readFile(path.join(root,'scripts/presentation_content.json'),'utf8'));
const f=JSON.parse(await fs.readFile(path.join(root,'submission/analysis-facts.json'),'utf8'));
const font='Microsoft YaHei',ink='#202632',red='#B52F38',muted='#626C7A';
const review=await p.inspect({select:'$.slides[*]',include:['id','index','elements.id','elements.kind','elements.text']});
await fs.writeFile(path.join(build,'source-inspection.json'),JSON.stringify(review.records,null,2));
// Keep the original 12-slide sequence and all three original editable charts.
// The user requested a visual redesign and full replacement of the presenter notes.
for(const record of review.records){
  p.delete(record.elements.filter(e=>e.kind==='shape'||e.kind==='textbox'||e.kind==='image').map(e=>e.id));
}
const master=p.masters.add('Nasdaq Lens revision body');
const layout=p.layouts.add('Screenshot and evidence');layout.setParentLayoutId(master.id);
const titleSlot=defineLayoutSlot(layout,{name:'Title',type:'title',index:0,position:{left:56,top:38,width:1165,height:65},style:{typeface:font,fontSize:'30pt',bold:true,color:ink,insets:0}});
const subSlot=defineLayoutSlot(layout,{name:'Subtitle',type:'subtitle',index:1,position:{left:58,top:112,width:1158,height:47},style:{typeface:font,fontSize:'16.5pt',color:muted,insets:0}});
addSlideNumber(master,{position:{left:1172,top:679,width:64,height:25},style:{typeface:font,fontSize:'10.5pt',color:muted,alignment:'right',insets:0}});
function txt(s,value,x,y,w,h,size='19.5pt',color=ink,bold=false,name='Body'){
 const a=s.shapes.add({name,geometry:'textbox',position:{left:x,top:y,width:w,height:h},fill:'none',line:{style:'solid',fill:'none',width:0}});
 a.text=value;a.text.style={typeface:font,fontSize:size,color,bold,insets:0};return a;
}
function rect(s,x,y,w,h,fill){return s.shapes.add({name:'Surface',geometry:'rect',position:{left:x,top:y,width:w,height:h},fill,line:{style:'solid',fill:'none',width:0}});}
async function pic(s,name,x,y,w,h){const b=await fs.readFile(path.join(root,'assets/presentation-screenshots',name+'.png'));return s.images.add({blob:b,contentType:'image/png',alt:'Nasdaq Lens网站实际运行截图 '+name,fit:'contain',position:{left:x,top:y,width:w,height:h}});}
function point(s,title,body,x,y,w=340){txt(s,title,x,y,w,40,'21pt',red,true,'Panel heading');txt(s,body,x,y+52,w,115,'18pt');}
function base(i,subtitle,sourceText){const s=p.slides.items[i];s.background.fill='#F5F6F8';if(i>0){s.setLayout(layout);fillLayoutSlot(s,titleSlot,content.slides[i].title);fillLayoutSlot(s,subSlot,subtitle);txt(s,'来源：'+sourceText,58,666,1125,34,'10.5pt',muted,false,'Source footer');}return s;}
let s=base(0,'','');
rect(s,0,0,20,720,red);txt(s,'Nasdaq Lens',70,95,1100,80,'42pt',red,true,'Title');
txt(s,'纳斯达克股票风险收益可视化\n与中文问数系统',70,220,1120,175,'34.5pt',ink,true,'Subtitle');
txt(s,'数据可视化技术课程项目',73,435,1100,45,'21pt',muted);
txt(s,'李晴  202400702062\n深圳技术大学  2024级数据科学与大数据技术',73,520,1130,94,'19.5pt');
s=base(1,'面向金融数据学习者，将历史比较组织成五个工作台','课程需求分析与网站实机截图');
point(s,'用户的问题','同一时间窗口，谁涨得更多？\n谁的波动和回撤更大？',58,200);
point(s,'网站的回答','比较图表与个股细节\n聚类分组与中文查询',58,407);
await pic(s,'overview',428,175,795,475);
s=base(2,'2023—2025年历史研究，正式分析限定为完整证券样本','Nasdaq成分股快照、东方财富行情与项目覆盖统计');
const numbers=[['101','官方快照证券代码'],['71','实际取得行情代码'],['63','完整历史分析样本']];
numbers.forEach((v,i)=>{txt(s,v[0],58,186+i*137,300,65,'36pt',red,true);txt(s,v[1],58,252+i*137,330,43,'18pt');});
await pic(s,'provenance',427,180,795,465);txt(s,'缺失行情未以模拟价格补齐',58,617,360,36,'16.5pt',muted);
s=base(3,'原始价格用于K线，前复权价格用于收益与风险计算','项目采集、计算和界面模块');
const stages=[['采集','公开日线接口\n记录来源和日期'],['校验','代码与日期对齐\n检查价格与缺失'],['计算','收益、波动、回撤\n标准化与聚类'],['展示','交互图表\n中文查询与导出']];
const nodes=stages.map((a,i)=>{const x=58+i*302;const box=rect(s,x,225,258,215,'#FFFFFF');txt(s,a[0],x+22,250,210,44,'24pt',red,true,'Panel heading');txt(s,a[1],x+22,321,220,95,'18pt');return box;});
for(let i=0;i<3;i++)s.shapes.connect(nodes[i],nodes[i+1],{kind:'straight',fromSide:'right',toSide:'left',line:{style:'solid',fill:'#A5ADB7',width:2},tail:{type:'triangle',width:'sm',length:'sm'}});
txt(s,'Pandas / NumPy          scikit-learn          Plotly / Streamlit',61,505,1160,50,'21pt',muted);
txt(s,'独立计算模块保证不同页面使用同一口径',61,580,1160,44,'19.5pt');
s=base(4,'同一起点的累计收益，配合排名与风险图理解差异','网站市场概览实机截图');
await pic(s,'cumulative',58,183,780,385);await pic(s,'ranking',865,181,354,390);
txt(s,'统一起点，比较区间价格变化',58,593,745,42,'19.5pt',red,true);
txt(s,'排名属于当前样本',865,593,354,42,'19.5pt',muted);
s=base(5,'63个完整证券样本，2023-01-03至2025-12-31','样本指标计算结果');
const returns=p.slides.items[5].charts.items[0];returns.position={left:55,top:190,width:820,height:400};
point(s,'75.7%','区间收益中位数',916,194,300);point(s,'34.2%','年化波动中位数',916,355,300);point(s,'−35.1%','最大回撤中位数',916,516,300);
s=base(6,'以苹果为例：价格走势与回撤分别回答不同的问题','网站AAPL个股分析实机截图');
await pic(s,'candles',58,187,808,228);await pic(s,'drawdown',58,430,808,227);
point(s,'原始价格K线','观察价格与20日均线\n结合成交量判断变化',908,217,305);
point(s,'窗口内回撤','衡量相对历史高点的下降\n与滚动波动率配合解读',908,438,305);
s=base(7,'三维特征先标准化，再比较分组质量','K值比较计算结果及网站K=2聚类实机截图');
const ks=p.slides.items[7].charts.items[0];ks.position={left:52,top:205,width:576,height:347};
await pic(s,'cluster-scatter',660,222,563,285);
txt(s,'K=2，轮廓系数约0.489',58,575,580,45,'21pt',red,true);
txt(s,'点大小反映最大回撤幅度',660,575,563,45,'18pt',muted);
s=base(8,'组编号没有优劣顺序，聚类描述当前窗口内的历史相似性','最优候选K=2的聚类结果');
const groups=p.slides.items[8].charts.items[0];groups.position={left:58,top:194,width:710,height:416};
point(s,'43与20个证券','分组用于进一步观察\n不能直接当作投资评级',830,230,380);
point(s,'解释边界','时间窗口变化会影响结果\n标准化不能消除离群点影响',830,440,380);
s=base(9,'识别股票、时间、指标和排名数量，展示解析条件与结果','网站中文问数实机截图及确定性查询计算模块');
txt(s,'与苹果近一年相关性最高的前5只股票',58,181,1160,56,'24pt',red,true);
await pic(s,'query-result',58,252,805,335);
point(s,'可核验的回答','排除参考股票自身\n相对时间锚定侧栏结束日\n结果支持CSV下载',905,268,310);
txt(s,'采用规则解析，无需大模型API密钥',58,615,1150,36,'18pt',muted);
s=base(10,'市场概览、个股、聚类、中文查询，最后核查数据来源','网站波动率问数实机截图');
await pic(s,'query-volatility',58,195,810,350);
point(s,'现场操作顺序','确认范围\n选择苹果\nK切换到2\n输入两条中文问题',914,196,300);
txt(s,'示例：比较苹果和微软近三个月的波动率',58,581,1170,45,'21pt',red,true);
s=base(11,'课程成果包含网站、真实缓存、作品文档与汇报材料','项目作品文档、功能验收及测试记录');
point(s,'已经完成','公开行情处理与可追溯来源\n十余类交互图表与风险聚类\n中文问数与CSV导出',58,216,560);
point(s,'后续改进','补充尚未覆盖的证券历史\n独立交易日历与多源核对\n扩展自然语言理解范围',680,216,535);
txt(s,'谢谢大家',58,546,1160,75,'36pt',red,true);
// Explicit native chart fonts and half-point sizes, preserving original chart data.
for(const page of p.slides.items)for(const chart of page.charts.items){
 chart.xAxis.textStyle={typeface:font,fontSize:'13.5pt',color:muted};
 chart.yAxis.textStyle={typeface:font,fontSize:'13.5pt',color:muted};
 chart.chartFill='#FFFFFF';chart.plotAreaFill='#FFFFFF';
}
let elapsed=0;
const clock=n=>`${Math.floor(n/60)}:${String(n%60).padStart(2,'0')}`;
for(let i=0;i<content.slides.length;i++){
 const c=content.slides[i];
 p.slides.items[i].speakerNotes.text=makeSpeakerNotesParagraphs({cues:[
 `计时提示（不朗读）：第${i+1}页，${clock(elapsed)}—${clock(elapsed+c.seconds)}，目标${c.seconds}秒，包含指图和停顿。`,
 `照读正文：${c.speech}`,
 `操作提示（不朗读）：${c.action}`
 ],sources:[c.source]});
 p.slides.items[i].speakerNotes.setVisible(true);elapsed+=c.seconds;
}
const draft=path.join(build,'revision-draft.pptx');await(await PresentationFile.exportPptx(p)).save(draft);
// Artifact import/export currently drops externalData. Restore the exact original
// workbook values/formulas after checking that every cached chart value is unchanged.
const portable=path.join(build,'revision-with-original-workbooks.pptx');
execFileSync(process.env.ARTIFACT_PYTHON,[path.join(root,'scripts/preserve_chart_workbooks.py'),source,draft,portable],{stdio:'inherit'});
for(let i=0;i<p.slides.items.length;i++){
 const image=await p.export({slide:p.slides.items[i],format:'png',scale:1});
 await fs.writeFile(path.join(build,`slide-${i+1}.png`),new Uint8Array(await image.arrayBuffer()));
}
const finalPath=path.join(root,'submission/202400702062-李晴-项目汇报-图文讲稿版.pptx');
const result=await finalizePresentation({workspaceDir:root,candidatePath:portable,finalPath,
 pythonExecutable:process.env.ARTIFACT_PYTHON,
 integrityValidatorPath:path.join(skill,'container_tools/inspect_presentation_package_integrity.py'),
 layoutValidatorPath:path.join(skill,'container_tools/inspect_presentation_layout_geometry.py'),
 layoutArgs:['--expected-slide-size-emu','12192000,6858000','--cover-role','preserve','--validate-bullet-geometry'],
 sourcePresentationPath:source,requestedSlideCount:12,requiredNativeChartOwnerSlides:[6,8,9],
 fontPolicy:{basis:'design',families:[font]},verifyArtifactToolImport:true,
 receiptPath:path.join(build,'validation.json')});
console.log(result);
