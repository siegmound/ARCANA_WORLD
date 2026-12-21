from pathlib import Path
p=Path(__file__).parent
s=(p/'gh95.cpp').read_text()
s=s.replace('omega=2*M_PI/(n*h)','omega=2*M_PI/(atoi(argv[8])*h)').replace('omega*h*j','omega*h*(j-n/2)').replace('double u=h*j','double u=h*(j-n/2)')
s=s.replace('for(int step=0;', '''vector<int> edge;
 for(int i=0;i<m;i++)for(int j=0;j<n;j++)
   if(i>=m-4||j<4||j>=n-4)edge.push_back(i*n+j);
 ifstream ghost("edge.bin",ios::binary);
 Grid poly(6*edge.size());
 auto setedge=[&](Grid& v,double x){
   for(size_t j=0;j<edge.size();j++)for(int k=0;k<22;k++){
     double r=0;for(int l=5;l>=0;l--)r=r*x+poly[l*edge.size()+j][k];
     v[edge[j]][k]=r;
   }
 };
 for(int step=0;''')
s=s.replace('  a=y;c=y;', '''  if(step%ns==0&&!ghost.read((char*)poly.data(),sizeof(V)*poly.size()))return 4;
  a=y;c=y;''').replace('   for(int i=0;i<m-2;i++){','''   setedge(a,(step%ns+(stage==0?0:stage==3?1:.5))/ns);
   for(int i=0;i<m-4;i++){''').replace('    for(int j=0;j<n;j++){','    for(int j=4;j<n-4;j++){')
s=s.replace('for(int i=0;i<m-3;i++)for(int j=0;j<n;j++){','for(int i=0;i<m-4;i++)for(int j=4;j<n-4;j++){')
s=s.replace('  if((step+1)%ns==0)','  setedge(y,(step%ns+1.)/ns);\n  if((step+1)%ns==0)')
(p/'patch.cpp').write_text(s)
