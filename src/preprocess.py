from tensorflow.keras.preprocessing.image import ImageDataGenerator


DATA_DIR = r"C:\Users\thimm\PycharmProjects\PythonProject2\Data\color"

IMG_SIZE = 224
BATCH_SIZE = 32


datagen = ImageDataGenerator(
    rescale=1./255,
    validation_split=0.2,
    rotation_range=20,
    zoom_range=0.2,
    horizontal_flip=True
)


train_generator = datagen.flow_from_directory(
    DATA_DIR,
    target_size=(IMG_SIZE, IMG_SIZE),
    batch_size=BATCH_SIZE,
    class_mode='categorical',
    subset='training'
)

val_generator = datagen.flow_from_directory(
    DATA_DIR,
    target_size=(IMG_SIZE, IMG_SIZE),
    batch_size=BATCH_SIZE,
    class_mode='categorical',
    subset='validation'
)


print("Class labels:", train_generator.class_indices)
