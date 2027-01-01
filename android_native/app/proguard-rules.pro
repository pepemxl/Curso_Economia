# kotlinx.serialization: conserva los serializers generados de los @Serializable.
-keepattributes *Annotation*, InnerClasses
-dontnote kotlinx.serialization.**
-keepclassmembers class com.aprendamosjuntos.economia.** {
    *** Companion;
}
-keepclasseswithmembers class com.aprendamosjuntos.economia.** {
    kotlinx.serialization.KSerializer serializer(...);
}
