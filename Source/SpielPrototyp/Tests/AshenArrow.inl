// Measure on the animated skeleton. Distances in centimetres, independent of the IK targets.
const V nock=rel("arrow_nock"),tip=rel("Arrow"),handle=rel("Bow");
const V ray=(tip-nock).GetSafeNormal();
const double left=V::Distance(rel("HandL"),handle);
const double right=V::Distance(rel("HandR"),nock);
auto offLine=[&](V point){return V::CrossProduct(point-nock,ray).Size();};
const double shaft=offLine(handle);
const double height=(nock+ray*V::DotProduct(handle-nock,ray)).Z-handle.Z;
const double fingers=FMath::Min(offLine(rel("index_02_l")),offLine(rel("thumb_03_l")));
const double hook=FMath::Min(V::Dist(rel("index_03_r"),nock),V::Dist(rel("middle_03_r"),nock));
const double cord=V::Distance(rel("string_top"),nock)+V::Distance(rel("string_bottom"),nock);
UE_LOG(LogTemp,Display,TEXT("ASHEN DRAW palms=%.2f/%.2f shaft=%.2f height=%.2f fingers=%.2f hook=%.2f string=%.2f"),left,right,shaft,height,fingers,hook,cord);
const bool contact=left>2. && left<4.6 && right>3. && right<8.5 && shaft>7. && shaft<10. && height>3. && fingers>1.8 && hook<5. && cord<.25 && FMath::Abs(V::Distance(tip,nock)-117.)<.1;
