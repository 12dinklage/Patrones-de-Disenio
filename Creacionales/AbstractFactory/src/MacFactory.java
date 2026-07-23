import java.awt.*;

// Cada fábrica concreta tiene una variante de producto
// correspondiente.
class MacFactory implements GUIFactory {
    @Override
    public Button createButton() {
        return new MacButton();
    }

    @Override
    public Checkbox createCheckbox() {
        return new MacCheckbox();
    }
}
