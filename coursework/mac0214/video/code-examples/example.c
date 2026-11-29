#ifdef CONFIG_ACPI
static int apply_acpi_orientation(struct iio_dev *indio_dev)
{
    // ...
}
#else
static int apply_acpi_orientation(struct iio_dev *indio_dev)
{
    return -EINVAL
}
#endif
