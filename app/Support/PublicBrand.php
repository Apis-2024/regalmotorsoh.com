<?php

declare(strict_types=1);

namespace App\Support;

final class PublicBrand
{
    public static function name(string $name): string
    {
        $name = trim($name);

        return $name;
    }
}
