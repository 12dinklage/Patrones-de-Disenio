// Los productos concretos son creados por las fábricas
// concretas correspondientes.
class WinButton implements Button {
    @Override
    public void paint() {
        System.out.println("Representa un botón en estilo Windows.");
    }
}