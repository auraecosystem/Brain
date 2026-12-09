// xdk-gen/src/go/generator.rs
use xdk_lib::language;

language! {
    name: Go,
    filters: [go_type, pascal_case, snake_case],
    class_casing: Casing::Pascal,
    operation_casing: Casing::Pascal,
    variable_casing: Casing::Snake,
    render: [
        multiple {
            render "models" => "{}/models.go",
            render "client" => "{}/client.go",
        },
        render "main_client" => "client.go"
    ],
    tests: [
        multiple {
            render "tests" => "{}_test.go",
        }
    ]
}
